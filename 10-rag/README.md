# 10권 · LLM은 어떻게 문서를 찾아 답하나

[온라인 본책](https://hyuunnn.github.io/learn-llm/10-rag/rag-book.html) · [로컬 HTML](rag-book.html) · [실습 코드](rag_lab.py)

검색 증강 생성(RAG)을 문서에서 근거를 찾고 답변의 주장과 인용을 검증하는 과정으로 다룹니다.

- 0~3장 · RAG의 흐름, 문서 청킹과 원문 위치, 한국어 BM25, 임베딩과 벡터 인덱스
- 4~6장 · 순위 결합, 재랭킹, 컨텍스트 예산, 인용과 단계별 평가
- 7~9장 · 접근 권한과 버전, 한국어 검색 실측, 긴 컨텍스트와 고급 RAG

## 실습

Python 3.9 이상에서 이 디렉터리로 이동한 뒤 실행합니다. 기본 검색은 표준 라이브러리만 사용합니다.

```sh
python3 rag_lab.py
python3 rag_lab.py --query-id Q16 --budget 85
python3 rag_lab.py --split-example --budget 220
python3 rag_lab.py --split-example --budget 85
```

마지막 두 명령은 같은 질문에서 원문, 한 문장 재작성, 두 하위 질문을 비교합니다. 검색 후보와 컨텍스트에 남은 근거를 각각 출력합니다. [8.3절](rag-book.html#query-split-lab)

E5와 RRF를 비교하려면 PyTorch와 Transformers를 설치합니다. 검증한 버전은 PyTorch 2.8.0과 Transformers 4.57.6입니다. 최초 실행에서 공개 E5 가중치 약 449 MiB를 내려받고, 이후에는 로컬 캐시를 사용할 수 있습니다.

```sh
python3 rag_lab.py --dense
python3 rag_lab.py --dense --local-only --budget 85
```

가상의 한국어 문서 조각 16개에서 질의별 후보 ID와 컨텍스트에 들어간 근거를 출력합니다. 실측 범위는 검색과 컨텍스트 선택입니다. 본책 5~6장에는 인용과 답변 검증의 설명용 사례가 있습니다.
