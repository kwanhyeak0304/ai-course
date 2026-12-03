import base64
import json
import re
import io
from flask import Flask, render_template, request
from openai import OpenAI
from PIL import Image

app = Flask(__name__)
# 업로드 용량 제한
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

# 12주차 함수 (그대로 사용)
client = OpenAI(base_url="https://krchoi.com/gemma4/v1", api_key="none", timeout=120)

def ask(prompt, image_bytes=None, mime="image/jpeg"):
    content = [{"type": "text", "text": prompt}]
    if image_bytes:
        url = f"data:{mime};base64," + base64.b64encode(image_bytes).decode()
        content.append({"type": "image_url", "image_url": {"url": url}})
    r = client.chat.completions.create(model="gemma4", messages=[{"role": "user", "content": content}])
    return r.choices[0].message.content

def parse_json(text):
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    try:
        return json.loads(m.group(1) if m else text)
    except (json.JSONDecodeError, TypeError):
        return None

def get_photo():
    for f in request.files.getlist("photo"):
        if f and f.filename:
            return f
    return None

def preprocess_image(image_bytes, mime):
    try:
        img = Image.open(io.BytesIO(image_bytes))
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        
        max_size = 1280
        if max(img.size) > max_size:
            img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        output = io.BytesIO()
        img.save(output, format="JPEG", quality=85)
        return output.getvalue(), "image/jpeg"
    except Exception as e:
        print(f"[경고] 이미지 처리 실패: {e}")
        return image_bytes, mime

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html", step="upload")

    photo = get_photo()
    if photo is None:
        return render_template("index.html", step="upload", error="사진을 먼저 골라 주세요.")

    original_data = photo.read()
    mime = photo.mimetype or "image/jpeg"
    
    processed_data, processed_mime = preprocess_image(original_data, mime)

    prompt = """이 사진은 냉장고 안이나 장바구니, 식재료 사진이다. 사진에 보이는 식재료 이름을 한국어로 읽어라.
다른 설명 없이 아래 형식의 JSON으로만 답하라.
양념·소스 병은 라벨을 읽을 수 있을 때만 넣는다. 확실하지 않은 것은 넣지 않는다.
식재료가 보이지 않으면 {"ingredients": []} 로 답하라.
{"ingredients": ["계란", "양파"]}"""

    print(f"[2단계] 재료 인식 시작 (Gemma4 대기 중...)")
    try:
        response_text = ask(prompt, processed_data, processed_mime)
        print(f"[Gemma4 응답 완료]")
        
        result = parse_json(response_text)
        
        ingredients = []
        if result and "ingredients" in result:
            raw_list = result["ingredients"]
            if isinstance(raw_list, list):
                seen = set()
                for item in raw_list:
                    if isinstance(item, str) and item.strip():
                        clean_item = item.strip()
                        if clean_item not in seen:
                            ingredients.append(clean_item)
                            seen.add(clean_item)
        
        print(f"[2단계] 인식 완료: {ingredients}")
        # 결과가 성공적으로 나왔을 때만 ingredients 화면으로 이동
        return render_template("index.html", step="ingredients", ingredients=ingredients)

    except Exception as e:
        print(f"[오류 발생] {e}")
        return render_template("index.html", step="upload", error="재료를 인식하는 중에 오류가 발생했습니다. 다시 시도해 주세요.")

@app.errorhandler(413)
def too_large(e):
    return render_template("index.html", step="upload", error="사진이 너무 큽니다. 20MB 이하로 올려 주세요."), 413

if __name__ == "__main__":
    # 서버 자체의 타임아웃을 고려해 실행
    app.run(host="0.0.0.0", port=5000, debug=True)
