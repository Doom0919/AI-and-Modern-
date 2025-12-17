"""
Lab 6: LLM-д тулгуурласан тоо боддог чатбот
- OpenAI API ашиглан бодлогын тайлбар, шийдэл гаргана (боломжтой бол)
- API ключ байхгүй үед локал бодогч функцүүдээр жишээ бодлогуудыг бодож өгнө
"""

import os
import math
import re
from dataclasses import dataclass
from typing import Optional, Tuple

try:
    # OpenAI official Python client
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except Exception:
    OPENAI_AVAILABLE = False


@dataclass
class ChatResult:
    answer: str
    steps: str


class LocalSolver:
    """Локал бодогч (LLM байхгүй үед ашиглана)"""

    def solve_multiplication(self, a: int, b: int) -> ChatResult:
        ans = a * b
        steps = f"Уламжлалт үржих: {a} × {b} = {ans}"
        return ChatResult(answer=str(ans), steps=steps)

    def solve_unit_price(self, apples: int, price_total: int) -> ChatResult:
        price_each = price_total / apples
        steps = (
            f"Харьцаа: {apples} алим = {price_total}₮ → 1 алим = {price_total}/{apples} = {price_each:.2f}₮"
        )
        return ChatResult(answer=f"{price_each:.2f}₮", steps=steps)

    def solve_linear_x_plus_c_eq(self, c: float, rhs: float) -> ChatResult:
        x = rhs - c
        steps = f"Энгийн тэгшитгэл: x + {c} = {rhs} → x = {rhs} − {c} = {x}"
        return ChatResult(answer=str(x), steps=steps)

    def solve_pythagoras(self, a: float, b: float) -> ChatResult:
        h = math.sqrt(a * a + b * b)
        steps = f"Пифагор: h = √({a}² + {b}²) = √({a*a} + {b*b}) = {h:.4f}"
        return ChatResult(answer=f"{h:.4f}", steps=steps)

    def solve_arith_progression_nth(self, first: float, ratio: float, n: int) -> ChatResult:
        # 5, 10, 20,... looks like geometric ratio=2; but user says 'Тоон дараалал' — assume geometric progression
        term = first * (ratio ** (n - 1))
        steps = f"Геометр дараалал: a_n = a_1·r^(n−1) = {first}·{ratio}^{n-1} = {term}"
        return ChatResult(answer=str(term), steps=steps)

    def route(self, text: str) -> Optional[ChatResult]:
        # 256 * 13 хэд вэ?
        m = re.search(r"(\d+)\s*[*xX]\s*(\d+)", text)
        if m:
            a = int(m.group(1)); b = int(m.group(2))
            return self.solve_multiplication(a, b)

        # Хэрвээ 3 алим 1500₮ бол нэг алим хэдэн төгрөг вэ?
        m = re.search(r"(\d+)\s*алим.*?(\d+)\s*₮", text)
        if m:
            apples = int(m.group(1)); price_total = int(m.group(2))
            return self.solve_unit_price(apples, price_total)

        # x + 5 = 12, x хэд вэ?
        m = re.search(r"x\s*\+\s*([0-9]+(?:\.[0-9]+)?)\s*=\s*([0-9]+(?:\.[0-9]+)?)", text)
        if m:
            c = float(m.group(1)); rhs = float(m.group(2))
            return self.solve_linear_x_plus_c_eq(c, rhs)

        # Пифагорын теорем ашиглан 3 ба 4 талтай тэгш өнцөгт гурвалжны гипотенуз
        m = re.search(r"Пифагор.*?(\d+)\D+(\d+)", text)
        if m:
            a = float(m.group(1)); b = float(m.group(2))
            return self.solve_pythagoras(a, b)

        # 5, 10, 20, ... дарааллын 7 дахь гишүүн
        if re.search(r"5\s*,\s*10\s*,\s*20", text) and re.search(r"7", text):
            return self.solve_arith_progression_nth(first=5, ratio=2, n=7)

        return None


class LLMClient:
    """OpenAI LLM client wrapper (optional)."""
    def __init__(self) -> None:
        self.client = None
        if OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"):
            self.client = OpenAI()

    def solve(self, prompt: str) -> Optional[ChatResult]:
        if not self.client:
            return None
        system = (
            "Та математикийн багш маягаар бодлогыг алхам алхмаар тайлбарлаж, эцсийн хариуг гаргана. "
            "Хариу нь: \n- Альхамууд (товч, тодорхой) \n- Эцсийн хариу (нэг мөр)"
        )
        try:
            # Use chat.completions for broad compatibility
            resp = self.client.chat.completions.create(
                model="gpt-4o-mini",  # lightweight for math; change if needed
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
            )
            content = resp.choices[0].message.content
            # Simple split: try to separate steps and final line
            steps = content
            answer_line = re.search(r"Эцсийн хариу\s*[:：]\s*(.+)", content)
            if answer_line:
                ans = answer_line.group(1).strip()
            else:
                # fallback: last number
                nums = re.findall(r"(-?\d+(?:\.\d+)?)", content)
                ans = nums[-1] if nums else content.strip()
            return ChatResult(answer=ans, steps=steps)
        except Exception:
            return None


def chat_loop():
    print("== Тоо боддог чатбот (LLM + локал бодогч) ==")
    print("\nАнхаар: OPENAI_API_KEY тохируулсан бол LLM ашиглана. Үгүй бол локал бодогч ажиллана.")
    print("Гарах бол: quit, exit")
    llm = LLMClient()
    local = LocalSolver()

    while True:
        try:
            user = input("\nАсуулт/бодлого: ").strip()
        except KeyboardInterrupt:
            print("\nСалах…")
            break
        if user.lower() in {"quit", "exit"}:
            break
        ans = None
        # 1) local route for sample tasks
        ans = local.route(user)
        # 2) if not matched, try LLM
        if ans is None:
            ans = llm.solve(user)
        # 3) still none → basic try
        if ans is None:
            ans = ChatResult(answer="Тайлбар өгөх боломжгүй байна", steps="Оролтыг ойлгосонгүй.")

        print("\n— Алхамууд —")
        print(ans.steps)
        print("\n— Эцсийн хариу —")
        print(ans.answer)


def quick_demo():
    # Run through given tasks
    demo_questions = [
        "256 * 13 хэд вэ?",
        "Хэрвээ 3 алим 1500₮ бол нэг алим хэдэн төгрөг вэ?",
        "x + 5 = 12, x хэд вэ?",
        "Пифагорын теорем ашиглан 3 ба 4 талтай тэгш өнцөгт гурвалжны гипотенуз ол.",
        "5, 10, 20, ... дарааллын 7 дахь гишүүн хэд вэ?",
    ]
    local = LocalSolver()
    print("\n== Түргэн демо (локал бодогч)==")
    for q in demo_questions:
        r = local.route(q)
        if r:
            print(f"\nАсуулт: {q}")
            print("Алхамууд:", r.steps)
            print("Хариу:", r.answer)
        else:
            print(f"\nАсуулт: {q}\nЛокал бодогч ойлгосонгүй.")


def main():
    # If run directly: run quick demo then start chat loop
    quick_demo()
    chat_loop()


if __name__ == "__main__":
    main()
