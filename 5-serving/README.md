# 서빙 시스템 심화 — 시리즈 5권

> **«서빙 시스템 심화 — continuous batching·chunked prefill·P/D 스케줄링»**
> 시리즈 1권(시간)·2권(구조)·3권(KV 메모리)·4권(가중치 메모리)에 이어,
> GPU와 클러스터를 여러 요청에 어떻게 배정하는지 다룹니다.

**[본책 열기 → serving-book.html](serving-book.html)** (그림과 데모는 오프라인에서도 동작)

## 이 책이 다루는 것

| 장 | 주제 | 핵심 |
|---|---|---|
| 0 | 지도 | 메모리 절약(3·4권)과 스케줄링(이 책)의 관계 |
| 1 | continuous batching | static의 패딩 낭비 → iteration-level 재편성(Orca) |
| 2 | chunked prefill | 긴 프롬프트의 ITL 스파이크 → 청크 끼워 넣기(Sarathi-Serve) |
| 3 | 스케줄링 정책 | 선점(RECOMPUTE/SWAP)·fairness·prefix-aware 라우팅 |
| 4 | P/D 분리 심화 | 풀 규모 산정·KV 전송·워커 배정 |
| 5 | 2025–26 서빙 지형 | vLLM V1·SGLang·TensorRT-LLM과 Dynamo·llm-d의 라우팅 사례 |
| 6 | 실전 | 지연 SLO·goodput·포화 곡선과 측정 예제 |
| 7 | 정리·FAQ | 스케줄링의 네 결정 |

**인터랙티브 2종** — static vs continuous batching 타임라인 · chunked prefill 시뮬레이터(TTFT↔ITL 절충)

## 시리즈 연결

- **1권**: 배치 상호작용(수용률↑→토큰↑→배치↑)의 스케줄링 전제
- **3권**: PagedAttention·prefix caching·7장(P/D·KV 스토어)의 확장
- **4권**: 스케줄러가 다룰 자원(가중치 메모리)을 만드는 책

## 함께 읽기

- [시리즈 1권](../1-speculative-decoding/) · [2권](../2-transformer-a-z/) · [3권](../3-kv-cache-optimization/) · [4권](../4-quantization/)
- [다음 권 · 추론 모델은 어떻게 만들어지나](../6-reasoning-models/reasoning-book.html) — 여러 풀이를 생성·검증할 때의 지연과 토큰 예산
- [7권 · 분산 추론](../7-distributed-inference/distributed-inference-book.html) — 한 워커 풀 안에서 가중치·KV·통신을 GPU에 배치하는 방법
