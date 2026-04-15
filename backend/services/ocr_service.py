import base64
import json
import os
import uuid
from datetime import datetime, timezone
from io import BytesIO

from langchain_upstage import ChatUpstage
from langchain_core.messages import HumanMessage, SystemMessage

from services.expense_store import save_expense


SYSTEM_PROMPT = """당신은 영수증 이미지를 분석하여 구조화된 JSON 데이터를 추출하는 전문가입니다.
반드시 아래 JSON 형식으로만 응답하세요. 마크다운 코드 블록이나 추가 설명 없이 순수 JSON만 반환하세요.

{
  "store_name": "가게 이름 (필수)",
  "receipt_date": "YYYY-MM-DD (필수, 날짜 불명확 시 오늘 날짜)",
  "receipt_time": "HH:MM (없으면 null)",
  "category": "식료품|외식|교통|쇼핑|의료|기타 중 하나",
  "items": [
    {"name": "품목명", "quantity": 1, "unit_price": 0, "total_price": 0}
  ],
  "subtotal": 0,
  "discount": 0,
  "tax": 0,
  "total_amount": 0,
  "payment_method": "신용카드|현금|기타 (없으면 null)"
}

숫자 필드는 반드시 정수 또는 실수로 반환하세요 (문자열 금지).
품목이 없으면 items를 빈 배열로 반환하세요."""


async def parse_receipt(file_bytes: bytes, content_type: str, raw_image_path: str) -> dict:
    image_data = _prepare_image(file_bytes, content_type)

    llm = ChatUpstage(
        api_key=os.environ["UPSTAGE_API_KEY"],
        model="solar-pro",
    )

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=[
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{content_type};base64,{image_data}"},
                },
                {"type": "text", "text": "이 영수증의 내용을 JSON 형식으로 추출해주세요."},
            ]
        ),
    ]

    response = await llm.ainvoke(messages)
    parsed = _extract_json(response.content)

    expense = {
        "id": str(uuid.uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "raw_image_path": raw_image_path,
        **parsed,
    }

    save_expense(expense)
    return expense


def _prepare_image(file_bytes: bytes, content_type: str) -> str:
    if content_type == "application/pdf":
        image_bytes = _pdf_to_image_bytes(file_bytes)
    else:
        image_bytes = file_bytes
    return base64.b64encode(image_bytes).decode("utf-8")


def _pdf_to_image_bytes(pdf_bytes: bytes) -> bytes:
    from pdf2image import convert_from_bytes
    from PIL import Image

    images = convert_from_bytes(pdf_bytes, first_page=1, last_page=1, dpi=150)
    buf = BytesIO()
    images[0].save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def _extract_json(text: str) -> dict:
    text = text.strip()
    # 마크다운 코드 블록 제거
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    return json.loads(text)
