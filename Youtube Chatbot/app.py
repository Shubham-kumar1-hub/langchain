import os
import re
from flask import Flask, render_template, request, redirect, url_for, session

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import (
    RunnableParallel,
    RunnablePassthrough,
    RunnableLambda
)
from langchain_core.output_parsers import StrOutputParser


# ================= FLASK SETUP =================

app = Flask(__name__)
app.secret_key = "CHANGE_THIS_SECRET_KEY_NOW"


# ================= ENV VARS ====================

os.environ["HUGGINGFACEHUB_API_TOKEN"] = "YOUR_HF_TOKEN"
os.environ["GOOGLE_API_KEY"] = "YOUR_GOOGLE_API_KEY"


# ================= GLOBAL STATE =================

retriever = None
main_chain = None
current_video_id = None


# ================= HELPERS =====================

def extract_video_id(url):
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
        r"(?:embed\/)([0-9A-Za-z_-]{11})",
        r"^([0-9A-Za-z_-]{11})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


# ================= CRITICAL FIX =================

def safe_get_transcript(video_id):
    """
    HARD-SAFE transcript fetch.
    Prevents XML parser crash when YouTube blocks server IP.
    """

    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

        # Prefer English
        transcript = None
        try:
            transcript = transcript_list.find_transcript(['en'])
        except:
            try:
                transcript = transcript_list.find_generated_transcript(['en'])
            except:
                transcripts = list(transcript_list)
                if transcripts:
                    transcript = transcripts[0]

        if not transcript:
            return None, "No usable transcript found."

        fetched = transcript.fetch()

        if not fetched or len(fetched) == 0:
            return None, "Transcript empty or blocked by YouTube."

        return fetched, None

    except (NoTranscriptFound, TranscriptsDisabled):
        return None, "No transcripts available for this video."

    except VideoUnavailable:
        return None, "Video unavailable or blocked in your region."

    except Exception as e:
        # 🔥 THIS IS THE XML PARSER CRASH FIX
        msg = str(e).lower()
        if "no element found" in msg or "xml" in msg:
            return None, "YouTube blocked transcript access from this server IP."
        return None, f"YouTube error: {str(e)}"


# ================= CORE LOGIC ===================

def process_video(video_url):
    global retriever, main_chain, current_video_id

    video_id = extract_video_id(video_url)
    if not video_id:
        return False, "Invalid YouTube URL or Video ID."

    current_video_id = video_id

    transcript, error = safe_get_transcript(video_id)
    if error:
        return False, error

    text = " ".join(chunk.get("text", "") for chunk in transcript)
    if not text.strip():
        return False, "Transcript contains no usable text."

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = splitter.split_text(text)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vectorstore = FAISS.from_texts(chunks, embeddings)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-pro",
        temperature=0.3
    )

    prompt = PromptTemplate.from_template("""
You are a helpful assistant answering questions using the context below.

Context:
{context}

Question:
{question}

If the answer is not in the context, say:
"I cannot find that information in the video."

Answer:
""")

    parallel = RunnableParallel({
        "context": retriever | RunnableLambda(format_docs),
        "question": RunnablePassthrough()
    })

    main_chain = parallel | prompt | llm | StrOutputParser()

    return True, "Video processed successfully."


# ================= ROUTES ======================

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        video_url = request.form.get("video_url")

        if not video_url:
            return render_template("index.html", error="Please enter a YouTube URL.")

        success, message = process_video(video_url)

        if success:
            session["video_processed"] = True
            session["video_id"] = current_video_id
            session["chat_history"] = []
            return redirect(url_for("chat"))

        return render_template("index.html", error=message)

    return render_template("index.html")


@app.route("/chat", methods=["GET", "POST"])
def chat():
    if not session.get("video_processed"):
        return redirect(url_for("index"))

    if request.method == "POST":
        question = request.form.get("question")

        if question and main_chain:
            try:
                answer = main_chain.invoke(question)
                session["chat_history"].append({
                    "question": question,
                    "answer": answer
                })
                session.modified = True

            except Exception as e:
                return render_template(
                    "chat.html",
                    video_id=session["video_id"],
                    chat_history=session["chat_history"],
                    error=str(e)
                )

    return render_template(
        "chat.html",
        video_id=session["video_id"],
        chat_history=session["chat_history"]
    )


@app.route("/reset")
def reset():
    session.clear()
    global retriever, main_chain, current_video_id
    retriever = None
    main_chain = None
    current_video_id = None
    return redirect(url_for("index"))


# ================= RUN =========================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
