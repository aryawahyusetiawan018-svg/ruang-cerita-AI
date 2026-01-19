from openai import OpenAI
client = OpenAI()

resp = client.responses.create(
    model="gpt-5-mini",
    input="Balas singkat: Halo, aku siap membantu."
)
print(resp.output_text)
