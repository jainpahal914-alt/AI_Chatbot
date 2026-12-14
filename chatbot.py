
import ollama

client = ollama.Client(
    host="http://127.0.0.1:11434",
    timeout=180.0
)


def get_ai_response(messages):

    stream = client.chat(
        model="llama3.2:1b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are Nexus AI, a professional "
                    "AI assistant. Give clear, accurate "
                    "and concise responses."
                )
            }
        ] + messages[-6:],
        stream=True,
        keep_alive="30m",
        options={
            "temperature": 0.5,
            "num_predict": 256,
            "num_ctx": 2048
        }
    )

    for chunk in stream:
        if chunk.message.content:
            yield chunk.message.content
