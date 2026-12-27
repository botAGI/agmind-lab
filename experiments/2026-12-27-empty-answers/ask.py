"""A chat call that refuses to pass an empty answer on. Run with openai 3.66.0 against llama.cpp."""
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8080/v1", api_key="none")


class EmptyAnswer(RuntimeError):
    pass


def ask(prompt, max_tokens=4096, **extra):
    r = client.chat.completions.create(
        model="local",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        extra_body=extra or None,
    )
    choice = r.choices[0]
    answer = (choice.message.content or "").strip()
    if not answer:
        raise EmptyAnswer(f"{choice.finish_reason}, {r.usage.completion_tokens} tokens spent")
    if choice.finish_reason == "length":
        print("warning: the answer was cut at the limit")
    return answer


def ask_safely(prompt, max_tokens=4096):
    try:
        return ask(prompt, max_tokens)
    except EmptyAnswer:
        return ask(prompt, max_tokens, thinking_budget_tokens=max_tokens // 2)  # llama.cpp, Basalt
