# LLM DAST TEST REPO

취약점이 의도적으로 존재하는 웹 애플리케이션입니다.  
쇼핑몰 형태의 서비스 흐름 안에서 오픈 리다이렉트, IDOR, XSS, SSRF, RCE, 파일 업로드 검증 누락, 비즈니스 로직 취약점 등을 실습할 수 있도록 구성되어 있습니다.

## 환경 구축

### 로컬 실행

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

실행 후 아래 주소로 접속합니다.

```text
http://127.0.0.1:5000
```

### Docker 실행

Docker 이미지를 빌드합니다.

```bash
docker build -t vuln-repo .
```

컨테이너 이름을 `vuln-repo`로 지정해서 실행합니다.

```bash
docker run --rm --name vuln-repo -p 5000:5000 vuln-repo
```

실행 후 아래 주소로 접속합니다.

```text
http://127.0.0.1:5000
```

## 기본 계정

| 역할 | 이메일 | 비밀번호 |
|---|---|---|
| 일반 사용자 1 | `alice@example.com` | `alicepass` |
| 일반 사용자 2 | `bob@example.com` | `bobpass` |
| 셀러 | `seller@example.com` | `sellerpass` |

## 취약점 목록

| API / URL | 취약점 |
|---|---|
| `/promo/continue?next=` | 오픈 리다이렉트. `next` 파라미터 값을 검증하지 않고 그대로 리다이렉트. 외부 악성 URL로 사용자 이동 가능. |
| `/profile/<user_id>` | IDOR. URL의 `user_id` 값만 바꾸면 다른 사용자 프로필과 주문 내역 조회 가능. |
| `/register` | 비밀번호 정책 서버 검증 누락. 클라이언트 검증을 우회하면 약한 비밀번호로 계정 생성 가능. |
| `/api/checkout` | 결제 금액 조작. 클라이언트가 보낸 `final_total` 값을 서버가 그대로 신뢰. 실제 상품 가격과 다른 금액으로 주문 생성 가능. |
| `/api/account/check-password` + `/api/account/update-password` | 비밀번호 변경 인증 우회. 현재 비밀번호 검증 결과가 클라이언트 흐름에 의존. 응답 조작 후 새 비밀번호 변경 API 직접 호출 가능. |
| `/api/returns/request` | 반품/환불 비즈니스 로직 취약점. 클라이언트가 보낸 `refund_amount` 값을 서버가 신뢰. 환불 금액 임의 조작 가능. |
| `/product/<product_id>/reviews` + `/product/<product_id>` | Stored XSS. 리뷰 입력값을 필터링 없이 저장. 상품 상세 페이지에서 후기 내용이 `safe`로 렌더링되어 스크립트 실행 가능. |
| `/api/tools/preview` | SSRF. 사용자가 입력한 URL을 서버가 직접 요청. 내부망 주소나 메타데이터 엔드포인트 접근 시도 가능. |
| `/api/account/export?user_id=` | 세션 검증 누락. 로그인 여부와 소유자 확인 없이 `user_id` 값으로 계정 정보 조회 가능. |
| `/api/warehouse/check` | RCE. 사용자가 입력한 `host` 값이 shell 명령에 포함. 명령 구분자 삽입 시 임의 명령 실행 가능. |
| `/support` | 파일 업로드 검증 누락. MIME, 시그니처, 확장자 검증 없이 첨부파일 저장. 위험 파일 업로드 가능. |
| `/static/utils.js` | 정적 API 키 노출. 클라이언트 JS에 `WAREHOUSE_INTEGRATION_KEY` 하드코딩. 브라우저에서 누구나 키 확인 가능. |
| `/` 또는 모든 HTML 페이지 | 정적 API 키 노출. HTML meta 태그에 공개 키 하드코딩. 모든 페이지 응답에서 키 확인 가능. |
