# KV 캐시 & 어텐션 최적화 — 시리즈 3권

> **«KV 캐시 & 어텐션 최적화 — 2025-26 추론의 진짜 병목»**
> LLM 추론에서 진짜 메모리를 잡아먹는 것은 가중치가 아니라 **KV 캐시**입니다. 이 책은 KV 캐시를
> 다섯 계층의 레버로 절약하는 방법을 원리 → 수치 → 실전 설정 순서로 정리합니다.

**[본책 열기 → kv-cache-book.html](kv-cache-book.html)** (단일 HTML, 외부 의존성 없음 — 클릭해서 바로 읽기)

---

## 이 책이 다루는 것

| 장 | 주제 | 핵심 |
|---|---|---|
| 0 | 이 책의 지도 | 절약 5계층(구조→관리→재사용→압축→희소) |
| 1 | KV 캐시 원론 | 공식 `2×L×H_kv×d_head×B`, 70B = 320 KiB/토큰 |
| 2 | 어텐션 구조(계층①) | GQA 4~8× · MLA 576 요소/층(decoupled RoPE) |
| 3 | PagedAttention(계층②) | 활용률 20%→90%+, 스루풋 2~4× |
| 4 | Prefix Caching(계층③) | vLLM 블록 해시·RadixAttention·API 캐싱 |
| 5 | KV 양자화(계층④) | FP8 2×(손익분기 ~7K 토큰)·KIVI 2비트·FP4 |
| 6 | 희소화·퇴출(계층⑤) | attention sink·H2O·SnapKV·Quest·NSA |
| 7 | 시스템 통합 | P/D 분리(goodput 2.1~7.4×)·KV 스토어(Mooncake) |
| 8 | 실전 | vLLM/SGLang 설정·측정(TTFT/ITL/히트율) |
| 9 | 정리·FAQ·미래 | 2026 구조 합체 사례(V3.2 DSA·V4.1-Flash) |

**인터랙티브 3종** — KV 계산기(모델 프리셋 4종) · 연속 할당 vs 페이징 데모 · prefix 히트 데모

## 시리즈 연결

- **1권(투기적 디코딩)**: KV 양자화×투기 디코딩 수용률(QuantSpec)·상태 롤백
- **2권(트랜스포머 A-Z)**: GQA/MLA 구조 상세(2권 4·6장)·네이티브 스파스(2권 8.3절)

## 참고자료 (33편)

본책 부록 B — vLLM·SGLang 공식 문서/블로그, arXiv 25편(2309.06180, 2402.02750, 2309.17453,
2404.14469, 2406.10774, 2502.11089, 2407.00079 등), DeepSeek V3/V3.2/V4.1 기술보고서,
API prompt caching 문서(OpenAI·Anthropic·DeepSeek).

## 함께 읽기

- [시리즈 1권 · 투기적 디코딩 완전 정복](../1-speculative-decoding/)
- [시리즈 2권 · 트랜스포머 A-Z](../2-transformer-a-z/)
