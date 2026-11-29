# 시리즈 2권 · 트랜스포머 A-Z

> Attention의 정의 한 줄(2017)에서 시작해, 위치 인코딩·어텐션 변형·MoE·하이브리드 SSM을 거쳐
> 2026년의 루프 트랜스포머와 네이티브 스파스까지 — **9년간의 구조 진화를 한 권으로.**
> "어떤 모델이 어떤 구조를 채택했고, 왜 그렇게 바뀌었나"를 한눈에 정리합니다.

**[📖 본책 열기: transformer-a2z.html](transformer-a2z.html)**

---

## 프레임 — 6개 축

현대 LLM은 결국 여섯 가지 선택의 조합입니다. "새 모델 나왔다"는 뉴스의 90%는 이 중 1~2개가 바뀐 이야기입니다.

| 축 | 진화 궤적 | 장 |
|---|---|---|
| ① 어텐션 | MHA → MQA → GQA → **MLA** → 희소·선형 | 4장·8장 |
| ② 위치 | sinusoidal → **RoPE** → ALiBi/NoPE · PI/NTK/YaRN | 3장 |
| ③ FFN | ReLU → GELU → **SwiGLU** → **MoE**(세분화+공유) | 5장·8장 |
| ④ 정규화·안정화 | Post-LN → Pre-LN → **RMSNorm** → QK-norm | 6장 |
| ⑤ 깊이·반복 | 고정 깊이 → **가중치 공유 루프**(Inkling과 가변 패스 연구) | 9장 |
| ⑥ 토큰 예측 | 다음 1개 → **MTP 내장**·드래프터 흡수 | 시리즈 1권 |

## 구성

| 장 | 내용 |
|---|---|
| 0 | 이 책의 지도 — 6개 축 + 9년 타임라인 |
| 1 | Attention의 탄생(2017) — Q·K·V 수식·multi-head·원문 하이퍼파라미터·**현대 블록 완전 해부**(1.6) |
| 2 | 디코더 전용의 시대 — GPT 계보·Kaplan/Chinchilla·Post-LN→Pre-LN |
| 3 | 위치 인코딩 — RoPE(상대 거리 내장)·ALiBi·NoPE·PI/NTK/YaRN |
| 4 | 어텐션 변형 — MQA·GQA·**MLA**·FlashAttention |
| 5 | FFN의 진화 — SwiGLU·**MoE 계보**(Switch→Mixtral→DeepSeek) |
| 6 | 학습 안정화 — RMSNorm 수식·**QK-norm**·z-loss |
| 7 | 모델 계보 — **Llama 표준의 성립** + 14개 모델 채택 지도 |
| 8 | 효율화 — DeepSeek-V3 정밀 설계·하이브리드 SSM(Mamba/Jamba/Qwen3-Next/Kimi Linear)·컨텍스트 1K→4M |
| 9 | **2025-26 — 루프 트랜스포머**(Universal Transformers→Coconut→TRM→**Inkling-2-Mini 해부**, Louapre의 소형 모델 실험)·네이티브 스파스·MTP 내장화 |
| 10 | 구조 선택의 지도·2027 전망 + 부록(용어집 30·참고문헌 67건) |

## 인터랙티브 4종

1. **어텐션 스케일링 데모** — √d_k 유무에 따라 가중치가 one-hot 포화되는 과정 확인
2. **RoPE 데모** — 두 위치를 함께 이동해 각도 차와 내적이 유지되는지 확인
3. **MoE 라우팅 시뮬레이터** — capacity factor를 바꿔 같은 배정에서 한도 초과량 비교
4. **루프 트레이드오프 시뮬레이터** — 패스 수와 출력 길이를 바꿔 총비용의 손익분기점 계산

## 참고 자료

- **Sebastian Raschka** — [LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/)(132개 모델 구조 다이어그램) · [The Big LLM Architecture Comparison](https://magazine.sebastianraschka.com/p/the-big-llm-architecture-comparison)(구성요소 정량 비교) — 구조 비교 축의 뼈대로 참조(다이어그램은 본 책 오리지널)
- **Inside LLMs** — [86개 인터랙티브 시각화](https://insidellms.com/table-of-contents_en.html) — 커리큘럼 검증 기준
- 원 논문 30여 편(arXiv 1706.03762 이하) + 2025-26 공식 블로그·모델카드 — 부록 B에서 각주 [n]과 연결

## 검증 방침

모델별 구성 사실은 **공식 기술보고서·config·모델카드**에 근거하며, 2차 출처 의존·미공개 항목은
본문에 명시합니다(예: Qwen3.8 구조·DeepSeek-V4 세부는 비공개/미검증). Inkling-2-Mini는
공식 블로그·모델카드·HF 협업 블로그로 아키텍처를 전수 교차 검증했습니다.

## 시리즈 1권과의 연결

축⑥(토큰 예측)의 전체 이야기 — 드래프터·수용률 수학·서빙 — 는
[시리즈 1권 «투기적 디코딩 완전 정복»](../1-speculative-decoding/speculative-decoding-book.html)이 담당합니다.
본 책 6.3절(DFlash2·DSpark·DFly2)·9장(MTP 내장화·Inkling의 DSpark 내장)과 정확히 맞물립니다.
