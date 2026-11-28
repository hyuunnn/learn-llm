# 양자화 완전 정복 — 시리즈 4권

> **«양자화 완전 정복 — FP8·INT4·GPTQ·AWQ, 가중치를 작게 저장하는 기술»**
> 7B 모델을 FP16으로 담으면 14GB, INT4로 담으면 4GB — **4분의 1**. 이 책은
> **가중치(weights) 양자화**만 다룹니다(KV 캐시는 [시리즈 3권 5장](../3-kv-cache-optimization/kv-cache-book.html#ch5)에서).

**[본책 열기 → quantization-book.html](quantization-book.html)** (단일 HTML, 외부 의존성 없음)

---

## 이 책이 다루는 것

| 장 | 주제 | 핵심 |
|---|---|---|
| 0 | 이 책의 지도 | 대상(가중치/KV/활성)·시점(PTQ/QAT)·포맷(INT/FP)의 3축 |
| 1 | 수치 표현 원리 | FP32/BF16/FP8 비트 구성·스케일·격자·그룹화 |
| 2 | RTN과 한계 | 8비트 무료·4비트 per-tensor 붕괴·보상의 부재 |
| 3 | GPTQ | 헤시안 가중 오차 보상(OBQ 실용화) |
| 4 | AWQ | 1% salient 채널·등가 스케일링 |
| 5 | 아웃라이어 전쟁 | LLM.int8·SmoothQuant(α)·회전 |
| 6 | FP8·FP4 시대 | 자동 적응 격자·MXFP4 vs NVFP4·gpt-oss |
| 7 | QAT·BitNet | fake quant·ternary 1.58비트 |
| 8 | 커널·서빙 실전 | Marlin·GGUF·QLoRA(NF4)·엔진 매트릭스·선택 체크리스트 |
| 9 | 정리·FAQ·미래 | 네이티브 저비트 체크포인트 시대 |

**인터랙티브 3종** — 양자화 시뮬레이터(비트·클리핑·아웃라이어) · 가중치 메모리 계산기(모델 프리셋 4종) ·
배치별 가속 데모("4비트는 언제 빠른가" — KV FP8 토글로 3권과 연결)

## 시리즈 연결

- **1권(투기적 디코딩)**: 양자화×수용률(FAQ)·무손실 수학의 전제
- **2권(트랜스포머 A-Z)**: Massive Activations·FP8 훈련(DeepSeek)·MoE 구조
- **3권(KV 캐시)**: 5장 KV 양자화와의 구별·보완(8장 데모 ③), 아웃라이어 현상의 공유(3권 6장)

## 참고자료

본책 부록 B — GPTQ·AWQ·SmoothQuant·LLM.int8()·QLoRA·BitNet 논문, vLLM·SGLang·llama.cpp 공식 문서,
gpt-oss MXFP4, Massive Activations 등.

## 함께 읽기

- [시리즈 1권 · 투기적 디코딩 완전 정복](../1-speculative-decoding/)
- [시리즈 2권 · 트랜스포머 A-Z](../2-transformer-a-z/)
- [시리즈 3권 · KV 캐시 & 어텐션 최적화](../3-kv-cache-optimization/)
