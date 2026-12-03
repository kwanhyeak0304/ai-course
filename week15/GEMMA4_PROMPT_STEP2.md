# 기말 과제 인수인계 문서

## 2. 프로젝트 요약

너는 대학생의 기말 과제 개발을 돕는다. 과제는 "스마트폰을 쓰면서 불편했던 점을 하나 골라 gemma4로 해결하는 프로그램 만들기"다.

- **불편한 점**: 자취방에서 저녁을 해 먹으려고 냉장고를 열면, 남은 재료를 하나씩 검색창에 쳐야 하고(P1), 검색한 레시피에는 없는 재료가 섞여 있어 열어 봐야 못 만드는 줄 알며(P2), 결국 메뉴를 정하지 못하고 배달을 시킨다(P3).
- **해결 방법**: 냉장고 사진을 한 장 올리면 gemma4가 재료를 읽고, 그 재료만으로 만들 수 있는 메뉴 3개를 "부족한 재료"와 함께 추천한다.
- **형태**: Python Flask 모바일 웹. 학생의 PC에서 서버를 켜고, 아이폰 16 Pro의 Safari로 접속해 쓴다.
- **모델**: 실습 서버의 gemma4 (`https://krchoi.com/gemma4/v1`, 모델 이름 `gemma4`). OpenAI 호환 API이고 사진 입력을 받는다.

## 3. 반드시 지킬 규칙

1. 모델 호출은 **Flask 서버(app.py)에서만** 한다. 브라우저(JavaScript)에서 gemma4를 부르지 않는다.
2. 모델 호출에는 아래 12주차 함수 `ask`, `parse_json`을 **그대로** 쓴다. 이름과 동작을 바꾸지 않는다.
3. 화면 규칙: `<meta name="viewport">` 유지, 버튼·입력창 높이 **48px 이상**, 모든 글자 **16px 이상**.
4. 화면 디자인은 7장의 "카드형" 색·글꼴·클래스를 그대로 쓴다. 새 색이나 새 글꼴을 추가하지 않는다.
5. 1단계에서 만든 기능(카메라·앨범 버튼 두 개, 미리보기, `get_photo()`, 413 처리)을 지우거나 망가뜨리지 않는다.
6. **한 번에 한 단계만** 만든다. 다음 단계 기능을 미리 넣지 않는다.
7. 답할 때는 바꾼 파일의 **전체 내용**을 준다. "나머지는 그대로" 같은 생략을 하지 않는다.
8. 코드 주석과 화면 글자는 한국어로 쓴다.
9. 새 라이브러리는 `flask`, `openai`, `Pillow(PIL)` 밖에 쓰지 않는다. 학생 PC에 이미 설치돼 있다 (Python 3.12, Flask 3.1, openai 3.14, Pillow 12).

12주차 함수 (그대로 쓴다):

```python
client = OpenAI(base_url="https://krchoi.com/gemma4/v1", api_key="none")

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
```

## 4. 지금 코드 상태 (1단계 완료)

### 4.1 파일 구성

```
week15/
├── PLAN.md        기획 문서 (계획). 처음 계획이므로 고치지 않는다
├── PROGRESS.md    단계별 진행 기록
├── TEST.md        단계별 테스트 결과
├── HANDOFF.md     이 문서
└── fridge/
    ├── app.py                 Flask 서버
    └── templates/index.html   화면 (한 파일, step 값으로 화면을 바꾼다)
```

### 4.2 app.py (1단계)

| 이름 | 하는 일 |
| --- | --- |
| `app.config["MAX_CONTENT_LENGTH"]` | 업로드 최대 20MB |
| `get_photo()` | 이름이 같은 사진 입력 2개(카메라, 앨범) 중 파일이 담긴 쪽을 돌려준다. 없으면 `None` |
| `index()` `GET /` | `step="upload"` 화면 |
| `index()` `POST /` | 사진이 없으면 `error="사진을 먼저 골라 주세요."`, 있으면 파일 이름·형식·크기를 터미널에 출력하고 `step="received"` 화면 |
| `too_large()` | 413 오류 시 안내 문구 |
| 실행 | `app.run(host="0.0.0.0", port=5000, debug=True)` |

### 4.3 index.html (1단계)

- Jinja2 `{% if step == "upload" %}` … `{% elif step == "received" %}` 로 화면을 나눈다.
- `upload` 화면: 미리보기 칸(`#preview`), "카메라로 찍기"(`capture="environment"`), "앨범에서 고르기", "재료 인식하기"(`#submit`, 사진을 고르기 전에는 `disabled`).
- 아래쪽 `<script>`: 사진을 고르면 미리보기를 보여 주고, 다른 쪽 입력을 비우고, `#submit`을 켠다.
- `received` 화면은 1단계 확인용이다. **2단계에서 재료 목록 화면으로 바꾼다.**

## 5. 남은 단계

각 단계는 "할 일 → 완료 조건 → 테스트" 순서로 진행한다. 테스트를 통과해야 다음 단계로 간다.

### 2단계: 재료 인식 (F2)

- **할 일**
  - 사진을 받으면 gemma4에게 사진과 아래 재료 인식 프롬프트를 보낸다.
  - 응답을 `parse_json`으로 읽어 `{"ingredients": [...]}`에서 재료 이름 목록을 꺼낸다. 문자열이 아닌 값, 빈 문자열, 중복은 버린다.
  - 재료 목록을 `step="ingredients"` 화면에 보여 준다 (2단계에서는 보기만, 고치기는 3단계).
  - 아이폰 사진은 크므로, gemma4에 보내기 전에 Pillow로 긴 변을 1280px 정도로 줄이고 JPEG로 바꾼다. Pillow가 열지 못하면 원본을 보낸다.
- **재료 인식 프롬프트** (PLAN 3.2)

  ```text
  이 사진은 냉장고 안이나 장바구니, 식재료 사진이다. 사진에 보이는 식재료 이름을 한국어로 읽어라.
  다른 설명 없이 아래 형식의 JSON으로만 답하라.
  양념·소스 병은 라벨을 읽을 수 있을 때만 넣는다. 확실하지 않은 것은 넣지 않는다.
  식재료가 보이지 않으면 {"ingredients": []} 로 답하라.
  {"ingredients": ["계란", "양파"]}
  ```

- **완료 조건**: 재료 사진을 올리면 재료 이름 목록이 화면에 나온다. 터미널에 인식 결과가 출력된다.
- **테스트**: 9장의 사진 T1~T5를 넣고 결과를 표로 적는다. 통과 기준은 재료 사진 3장(T1~T3)에서 실제 재료의 70% 이상을 맞히고, 재료 없는 사진(T5)에서는 빈 목록이 나오는 것이다.

### 3단계: 재료 수정 (F3)

- **할 일**
  - `ingredients` 화면에서 재료마다 체크박스(`name="ing"`, 처음에는 모두 체크)를 보여 준다.
  - 빠진 재료를 적는 입력 칸(`name="extra"`, 쉼표로 여러 개)과 "이 재료로 메뉴 추천받기" 버튼을 둔다.
  - 폼은 `POST /`로 보내고, 어느 버튼인지 구분하도록 `name="action"` 값(`recognize` / `recommend`)을 쓴다.
  - 3단계에서는 추천 대신, 확정된 재료 목록(체크된 것 + 추가한 것, 중복 제거)을 터미널과 화면에 보여 준다.
- **완료 조건**: 체크를 해제한 재료는 빠지고, 추가한 재료는 들어간다. 재료가 하나도 없으면 "재료를 하나 이상 골라 주세요"를 보여 준다.
- **테스트**: 재료 1개 해제 + 1개 추가 후 확정 목록을 터미널 로그로 확인한다.

### 4단계: 메뉴 추천 (F4)

- **할 일**
  - 확정 재료로 아래 메뉴 추천 프롬프트를 보내 메뉴 3개를 받는다.
  - 서버에서 검증한다: `uses` 중 확정 재료 목록에 없는 것은 `missing`으로 옮긴다. 기본 양념(소금, 후추, 간장, 설탕, 식용유, 물)은 없어도 된다. "계란"과 "달걀"처럼 이름이 조금 다를 수 있으니 한쪽이 다른 쪽을 포함하면 같은 재료로 본다.
  - `step="menus"` 화면에 메뉴 카드 3장을 보여 준다 (7.3 카드 모양).
  - "재료 고치기"(재료 화면으로 돌아가기, 재료 목록은 hidden 입력으로 유지)와 "다른 메뉴 3개 더 보기"(같은 재료로 다시 추천, 앞 메뉴 이름은 제외) 버튼을 둔다.
- **메뉴 추천 프롬프트** (PLAN 3.2)

  ```text
  내가 가진 재료: {재료 목록}
  기본 양념(소금, 후추, 간장, 설탕, 식용유)은 있다고 가정한다.
  위 재료만으로 만들 수 있는 집밥 메뉴 3개를 추천하라. 주재료는 반드시 내가 가진 재료 안에서 고른다.
  다른 설명 없이 아래 형식의 JSON으로만 답하라.
  {"menus": [{"name": "메뉴 이름", "minutes": 15, "uses": ["계란"], "missing": [], "steps": ["1단계", "2단계"]}]}
  ```

- **완료 조건**: 메뉴 이름, 조리 시간, 사용 재료, 부족한 재료, 간단한 순서가 카드로 나온다.
- **테스트**: 같은 재료로 3번 요청해 9개 메뉴의 주재료가 모두 목록 안에 있는지 보고, `parse_json` 실패 횟수를 센다.

### 5단계: 오류 처리 (F5)

- **할 일**
  - `parse_json` 결과가 `None`이면 같은 요청을 **1번만** 다시 보내고, 그래도 실패하면 안내 문구를 보여 준다.
  - 모델 서버 연결 실패(`openai.APIConnectionError`, `openai.APITimeoutError`, `openai.APIStatusError`)는 잡아서 "모델 서버에 연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요"를 보여 준다. `OpenAI(...)`에 `timeout`을 준다 (예: 90초).
  - 재료를 못 찾으면 "재료를 찾지 못했습니다"와 직접 입력 칸을 보여 준다.
  - 모델을 기다리는 동안 버튼을 "인식 중…"으로 바꾸고 두 번 눌리지 않게 막는다 (JavaScript, 모델 호출은 하지 않음).
- **완료 조건**: 아래 E1~E4 모두 안내 문구가 나오고 다시 시도할 수 있다. 어떤 경우에도 500 오류 화면이 뜨지 않는다.

| 번호 | 상황 | 만드는 방법 | 기대 화면 |
| --- | --- | --- | --- |
| E1 | 사진 없이 보내기 | 파일을 고르지 않고 버튼 누르기 | "사진을 먼저 골라 주세요" (1단계에서 이미 됨) |
| E2 | 식재료 없는 사진 | T5 사진 | "재료를 찾지 못했습니다" + 직접 입력 칸 |
| E3 | 모델이 JSON이 아닌 답을 줌 | 테스트 때만 `parse_json`이 `None`을 돌려주게 바꾸기 | 1번 재요청 후 안내 문구 |
| E4 | 모델 서버 응답 실패 | 테스트 때만 `base_url`을 잘못된 주소로 바꾸기 | "모델 서버에 연결하지 못했습니다…" |

### 6단계: 실제 아이폰 확인

- 코드 변경은 거의 없다. 학생이 아이폰 16 Pro Safari로 처음부터 끝까지 써 보고 `TEST.md`에 적는다 (방법은 PLAN 6.3).
- **아이폰으로 확인하기 전에 `debug=True`를 끈다.** PC가 학교망 공개 주소에 있어서, 디버거가 켜져 있으면 같은 망의 다른 사람이 오류 화면에서 코드를 실행할 수 있다. 예: `debug=os.environ.get("FLASK_DEBUG") == "1"`.

## 6. 화면 흐름

```
upload ──(사진 + action=recognize)──▶ ingredients ──(action=recommend)──▶ menus
   ▲                                     ▲   │                               │
   └──── "다른 사진" ─────────────────────┘   └─ 재료 0개면 같은 화면 + 안내 ◀─┘ "재료 고치기"
```

- 상태는 세션 없이 폼의 hidden 입력으로 넘긴다 (재료 목록, 앞에서 추천된 메뉴 이름).

## 7. 화면 디자인 규칙 (Claude Design 시안 B "카드형")

### 7.1 색과 글꼴 (index.html `:root`에 이미 있음)

| 변수 | 값 | 쓰는 곳 |
| --- | --- | --- |
| `--bg` | `#FFF8F1` | 배경 (크림) |
| `--text` | `#2B1D14` | 본문 글자 |
| `--sub` | `#6B5646` | 설명 글자 |
| `--line` | `#EADBCB` | 테두리 |
| `--accent` | `#B4410F` | 주 버튼, 조리 시간 (주황) |
| `--ok-bg` / `--ok-text` | `#E7F4EC` / `#1E6B3E` | "지금 바로 가능" 배지 |
| `--warn-bg` / `--warn-text` | `#FDECE2` / `#9A3412` | "부족: ○○" 배지, 오류 안내 |

- 제목(`h1`): Gowun Dodum 28px. 본문: Noto Sans KR 16px 이상.

### 7.2 이미 있는 클래스 (새로 만들지 말고 이것을 쓴다)

| 클래스 | 모양 |
| --- | --- |
| `.card` | 흰 카드, 둥근 모서리 18px, 옅은 그림자 |
| `.sub` | 설명 글 |
| `.badge.ok` / `.badge.warn` | 초록 / 주황 배지 |
| `.file-btn.primary` / `.file-btn.secondary` | 주황 버튼 / 흰 버튼 (파일 입력용 label) |
| `button[type=submit]` | 진한 갈색 큰 버튼 (높이 54px) |
| `.back` | 흰 테두리 링크 버튼 (높이 48px) |

### 7.3 메뉴 카드 모양 (4단계)

```
┌─────────────────────────────┐
│ 김치찌개                20분 │  ← 이름 20px 굵게, 시간은 --accent
│ 김치 · 두부 · 대파 · 양파     │  ← 사용 재료, --sub
│ [지금 바로 가능]              │  ← missing 없으면 .badge.ok
│ ▸ 만드는 법                  │  ← <details>로 접어 둔 steps 목록
└─────────────────────────────┘
  missing이 있으면 배지: [부족: 고춧가루] (.badge.warn)
```

## 8. 단계별 커밋 메시지

| 단계 | 커밋 메시지 |
| --- | --- |
| 2 | `15주차 2단계: gemma4 재료 인식` |
| 3 | `15주차 3단계: 재료 수정 기능` |
| 4 | `15주차 4단계: 메뉴 추천` |
| 5 | `15주차 5단계: 오류 처리` |
| 6 | `15주차 6단계: 실제 스마트폰 확인` |

- `week15/fridge/__pycache__/`는 커밋하지 않는다.
- `week09/` 폴더는 이 과제와 관계없으므로 함께 커밋하지 않는다.

## 9. 테스트 사진 (2단계)

직접 찍은 사진이 가장 좋다. 직접 찍기 전에는 아래의 자유 라이선스 사진으로 먼저 확인할 수 있다. 라이선스 때문에 사진 파일은 저장소에 올리지 않고 출처만 적는다.

| 번호 | 사진 | 실제 재료 (사람이 보고 센 것) | 출처 (Wikimedia Commons, 라이선스) |
| --- | --- | --- | --- |
| T1 | 냉장고 안 | 계란, 요거트, 치즈, 주스, 탄산음료, 생수 (6) | `File:Food into a refrigerator - 20111002.jpg` (CC0) |
| T2 | 장바구니 | 강낭콩, 얼룩무늬 콩, 서양배, 토마토, 브로콜리, 피망 (6) | `File:Grocery bag of healthy foods.jpg` (퍼블릭 도메인) |
| T3 | 재료 1개 | 양파 (1) | `File:Onion on White.JPG` (CC BY-SA 3.0) |
| T4 | 거의 빈 냉장고 | 레몬 1개만 있음 → `레몬` 또는 빈 목록 | `File:Empty fridge.jpg` (CC BY-SA 3.0) |
| T5 | 풍경 (식재료 아님) | 없음 → 빈 목록 | `File:Mountains in snow, Mountain lake, Chola Valley, Nepal, Himalayas.jpg` (CC BY 4.0) |

## 10. 단계별 요청문 (학생이 복사해서 쓴다)

**2단계**

```text
위 인수인계 문서와 현재 app.py, index.html을 읽고 2단계(재료 인식, F2)만 만들어 줘.
- 3장의 규칙을 지켜 줘.
- 코드를 쓰기 전에, 정해야 할 것이 있으면 먼저 질문해 줘.
- 바꾼 파일은 전체 내용을 주고, 무엇을 왜 바꿨는지 짧게 설명해 줘.
- 마지막에 2단계를 어떻게 테스트하면 되는지 순서대로 알려 줘.
```

**3~5단계**: 위 요청문에서 "2단계(재료 인식, F2)"를 "3단계(재료 수정, F3)", "4단계(메뉴 추천, F4)", "5단계(오류 처리, F5)"로 바꿔 쓴다.

**오류가 났을 때**

```text
아래 오류가 났어. 원인과 고친 파일 전체를 알려 줘. 3장의 규칙은 그대로 지켜 줘.
[오류 메시지 전체]
[오류가 난 파일 전체]
```

## 11. 알려진 함정

| 함정 | 대응 |
| --- | --- |
| 이름이 `photo`인 입력이 2개라 빈 쪽을 읽을 수 있다 | 반드시 `get_photo()`로 읽는다 |
| 아이폰 사진은 수 MB라 느리다 | gemma4에 보내기 전에 크기를 줄인다 (2단계) |
| 아이폰 HEIC | Safari가 보통 JPEG로 바꿔 보낸다. Pillow가 못 열면 원본을 보낸다 |
| gemma4가 JSON 앞뒤에 ```json 코드 블록을 붙인다 | `parse_json`이 처리한다. 직접 `json.loads`하지 않는다 |
| gemma4가 없는 재료를 쓰는 메뉴를 준다 | 4단계 서버 검증으로 `missing`에 옮긴다 |
| 크롬 로그의 `GET /.well-known/appspecific/com.chrome.devtools.json 404` | 크롬 개발자 도구가 보내는 요청이다. 무시한다 |
| 학교망에서 `debug=True` | 아이폰 확인 전에 끈다 (5장 6단계) |
| 새로 추가하는 글자나 버튼이 16px / 48px 기준보다 작다 | 단계마다 크롬 기기 모드로 확인한다 |

---

# 현재 코드

## week15/fridge/app.py

```python
from flask import Flask, render_template, request

app = Flask(__name__)
# 아이폰 사진은 한 장에 수 MB라서 여유 있게 20MB까지 받는다.
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024


def get_photo():
    """카메라 버튼과 앨범 버튼 중 실제로 파일이 담긴 쪽을 돌려준다. 없으면 None."""
    for f in request.files.getlist("photo"):
        if f and f.filename:
            return f
    return None


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html", step="upload")

    photo = get_photo()
    if photo is None:
        return render_template("index.html", step="upload", error="사진을 먼저 골라 주세요.")

    data = photo.read()
    mime = photo.mimetype or "image/jpeg"
    print(f"[1단계] 사진 받음: {photo.filename}, {mime}, {len(data):,} bytes")
    return render_template(
        "index.html",
        step="received",
        filename=photo.filename,
        mime=mime,
        size_kb=round(len(data) / 1024),
    )


@app.errorhandler(413)
def too_large(e):
    return render_template("index.html", step="upload", error="사진이 너무 큽니다. 20MB 이하로 올려 주세요."), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
```

## week15/fridge/templates/index.html

```html
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>오늘 저녁 뭐 먹지</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Gowun+Dodum&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  /* Claude Design 시안 B(카드형) 색과 글꼴 */
  :root {
    --bg: #FFF8F1;
    --text: #2B1D14;
    --sub: #6B5646;
    --line: #EADBCB;
    --accent: #B4410F;
    --ok-bg: #E7F4EC;
    --ok-text: #1E6B3E;
    --warn-bg: #FDECE2;
    --warn-text: #9A3412;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 16px;
  }
  main {
    max-width: 480px;
    margin: 0 auto;
    padding: 32px 18px 40px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  h1 {
    margin: 0;
    font-family: 'Gowun Dodum', sans-serif;
    font-weight: 400;
    font-size: 28px;
    line-height: 1.3;
  }
  .sub { margin: 0; color: var(--sub); font-size: 16px; }
  .card {
    background: #FFFFFF;
    border-radius: 18px;
    padding: 16px;
    box-shadow: 0 1px 3px rgba(43, 29, 20, 0.08);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .preview {
    width: 100%;
    aspect-ratio: 4 / 3;
    border-radius: 12px;
    border: 1.5px dashed var(--line);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--sub);
    font-size: 16px;
    overflow: hidden;
  }
  .preview img { width: 100%; height: 100%; object-fit: cover; }
  /* 파일 입력은 숨기고 label을 버튼처럼 보이게 한다 (높이 48px 이상) */
  .file-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 54px;
    border-radius: 16px;
    font-size: 17px;
    font-weight: 700;
    cursor: pointer;
  }
  .file-btn input { position: absolute; width: 1px; height: 1px; opacity: 0; }
  .file-btn.primary { background: var(--accent); color: #FFFFFF; }
  .file-btn.secondary { background: #FFFFFF; color: var(--accent); border: 1px solid var(--line); min-height: 48px; font-size: 16px; font-weight: 500; }
  button[type=submit] {
    min-height: 54px;
    border: 0;
    border-radius: 16px;
    background: var(--text);
    color: #FFFFFF;
    font-size: 17px;
    font-weight: 700;
    font-family: inherit;
  }
  button[type=submit]:disabled { background: #CDBFB2; }
  .badge {
    align-self: flex-start;
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 16px;
    font-weight: 500;
  }
  .badge.ok { background: var(--ok-bg); color: var(--ok-text); }
  .badge.warn { background: var(--warn-bg); color: var(--warn-text); }
  .back {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 48px;
    border-radius: 16px;
    border: 1px solid var(--line);
    background: #FFFFFF;
    color: var(--text);
    text-decoration: none;
    font-size: 16px;
  }
  dl { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: 6px 12px; font-size: 16px; }
  dt { color: var(--sub); }
  dd { margin: 0; word-break: break-all; }
</style>
</head>
<body>
<main>
{% if step == "upload" %}
  <h1>냉장고 사진 한 장으로<br>오늘 저녁 정하기</h1>
  <p class="sub">재료를 타이핑하지 않아도 돼요</p>

  {% if error %}<p class="badge warn" role="alert">{{ error }}</p>{% endif %}

  <form class="card" method="post" enctype="multipart/form-data">
    <div class="preview" id="preview">사진을 찍거나 골라 주세요</div>
    <label class="file-btn primary">
      카메라로 찍기
      <input type="file" name="photo" accept="image/*" capture="environment">
    </label>
    <label class="file-btn secondary">
      앨범에서 고르기
      <input type="file" name="photo" accept="image/*">
    </label>
    <button type="submit" id="submit" disabled>재료 인식하기</button>
  </form>

{% elif step == "received" %}
  <h1>사진을 받았어요</h1>
  <p class="sub">1단계 확인 화면입니다. 2단계에서 이 사진으로 재료를 인식합니다.</p>
  <div class="card">
    <span class="badge ok">서버 전송 성공</span>
    <dl>
      <dt>파일 이름</dt><dd>{{ filename }}</dd>
      <dt>형식</dt><dd>{{ mime }}</dd>
      <dt>크기</dt><dd>{{ size_kb }} KB</dd>
    </dl>
  </div>
  <a class="back" href="/">다른 사진 올리기</a>
{% endif %}
</main>

<script>
  // 사진을 고르면 미리보기를 보여 주고 "재료 인식하기" 버튼을 켠다.
  // 두 입력 중 하나만 서버로 가도록 다른 쪽은 비운다.
  const inputs = document.querySelectorAll('input[name="photo"]');
  const preview = document.getElementById('preview');
  const submit = document.getElementById('submit');
  inputs.forEach((input) => {
    input.addEventListener('change', () => {
      const file = input.files[0];
      if (!file) return;
      inputs.forEach((other) => { if (other !== input) other.value = ''; });
      const img = document.createElement('img');
      img.src = URL.createObjectURL(file);
      img.alt = '고른 사진 미리보기';
      preview.replaceChildren(img);
      submit.disabled = false;
    });
  });
</script>
</body>
</html>
```

---

# 이번 요청

위 인수인계 문서와 현재 app.py, index.html을 읽고 2단계(재료 인식, F2)만 만들어 줘.
- 3장의 규칙을 지켜 줘.
- 코드를 쓰기 전에, 정해야 할 것이 있으면 먼저 질문해 줘.
- 바꾼 파일은 전체 내용을 주고, 무엇을 왜 바꿨는지 짧게 설명해 줘.
- 마지막에 2단계를 어떻게 테스트하면 되는지 순서대로 알려 줘.
