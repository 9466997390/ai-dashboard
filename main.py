from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import pandas as pd
import matplotlib.pyplot as plt
from openai import OpenAI

# 🔑 API KEY (apni NEW key yaha daal)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI()

# ✅ CORS (frontend connect ke liye)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🏠 Home
@app.get("/")
def home():
    return {"message": "Server chal raha hai 🚀"}


# 📤 Upload CSV
@app.post("/upload")
async def upload(file: UploadFile):
    df = pd.read_csv(file.file)
    df.to_csv("data.csv", index=False)

    return {
        "message": "File uploaded successfully ✅",
        "columns": list(df.columns)
    }


# 📊 Average
@app.get("/average")
def get_average():
    df = pd.read_csv("data.csv")
    return {"average_salary": df["salary"].mean()}


# 📈 Chart (image return karega)
@app.get("/chart")
def create_chart():
    df = pd.read_csv("data.csv")

    df["salary"].plot(kind="bar")
    plt.title("Salary Chart")
    plt.savefig("chart.png")
    plt.close()

    return FileResponse("chart.png")


# 🤖 AI + fallback
@app.get("/ask")
def ask_ai(question: str):
    df = pd.read_csv("data.csv")

    try:
        prompt = f"""
        You are a data analyst.

        Data columns: {list(df.columns)}

        Sample data:
        {df.head().to_string()}

        Question: {question}

        Answer clearly based on the data.
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )

        return {
            "answer": response.choices[0].message.content,
            "source": "AI 🤖"
        }

    except Exception:
        q = question.lower()

        if "average" in q:
            return {
                "answer": f"Average salary is {df['salary'].mean()}",
                "source": "Local ⚡"
            }

        elif "max" in q or "highest" in q:
            return {
                "answer": f"Highest salary is {df['salary'].max()}",
                "source": "Local ⚡"
            }

        elif "min" in q or "lowest" in q:
            return {
                "answer": f"Lowest salary is {df['salary'].min()}",
                "source": "Local ⚡"
            }

        else:
            return {
                "answer": "AI not working (no credits). Try average, max, min.",
                "source": "Fallback ⚠️"
            }