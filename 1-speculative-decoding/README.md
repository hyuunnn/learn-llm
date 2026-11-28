# 시리즈 1권 · 투기적 디코딩 완전 정복

> LLM이 왜 한 글자씩 말하는가? GPU는 그 사이 무엇을 할까?
> **"먼저 치고, 나중에 검증한다"** — CPU 세계에서 50년 전에 나온 이 아이디어가
> LLM 추론을 2~7배 빠르게 만든 과정을, 필요한 전공 지식부터 최신 연구까지 한 권으로 정리했습니다.

**[📖 본책 열기: speculative-decoding-book.html](speculative-decoding-book.html)** ·
**[🎬 별첨 열기: detail-drafters.html](detail-drafters.html)**

---

## 이 책이 다루는 것

- **왜 느린가** — 자기회귀 디코딩, KV 캐시, "메모리 병목"이라는 근본 비효율 (1장)
- **핵심 원리** — draft-then-verify 프레임워크와 CPU 분기 예측과의 대응 (2장)
- **무손실의 수학** — 수정된 거절 샘플링의 3줄 증명, 수용률 α, 속도 공식 (3장 + 시뮬레이터 2종)
- **방법론 4계열** — 드래프트 모델 / draft-free / 헤드·MTP / 피처 공간·EAGLE (4~7장)
- **2025-26 신형** — DFlash2·DSpark·DFly2·동적 드래프트·추론 모델 시대·배치 상호작용 (8장)
- **실전** — vLLM `speculative_config`·수용 지표(τ) 측정·의사결정 트리·트러블슈팅 (9장)
- **정리·FAQ·용어집·참고문헌 44건** (10장 + 부록)

## 구성

| 장 | 내용 |
|---|---|
| 0 | 이 책의 지도 — 방법론 5계열 전체 지도 |
| 1 | LLM은 왜 한 토큰씩 말하는가 — 자기회귀·KV 캐시·메모리 병목·샘플링 |
| 2 | '투기'라는 아이디어 — CPU 분기 예측과의 대응, 시간선 비교 |
| 3 | **무손실의 수학** — 수정된 거절 샘플링 증명 + 시뮬레이터 2종 |
| 4 | 드래프트 모델의 세계 — SpS·DistillSpec·BiLD·SpecInfer(트리 어텐션)·SpecExec |
| 5 | 드래프트 모델 없이 — PLD·REST·Suffix·Lookahead·Draft&Verify·LayerSkip·Kangaroo |
| 6 | 모델에 드래프터를 심다 — Medusa·DeepSeek MTP·**DFlash2·DSpark·DFly2** |
| 7 | 피처 공간의 투기 — EAGLE 1/2/3 |
| 8 | 최신 동향 — 동적 γ·추론 모델 시대·배치 상호작용·비판론 |
| 9 | 실전 — vLLM 설정·지표 측정·의사결정 트리 |
| 10 | 정리·FAQ + 부록(용어집·참고문헌) |

## 별첨 · detail-drafters.html

요즘 핫한 드래프터 4종의 **내부 동작을 단계별 그림과 인터랙티브로** 해설하는 심화 문서:

- **MTP** — 분기(Medusa) vs 사슬 구조, 4단계 사이클 플레이어
- **DFlash2** — 후미 감쇠 문제, 투탭 동적 합성곤·저랭크 경로 선택기, **선택기 ON/OFF 데모**
- **DSpark** — 준자기회귀 구조, 요청별 검증 길이 배정(confidence-scheduled) 시각화
- **DFly2** — 체크포인트 네이티브, 공유 KV·희소 인덱스 재활용 메커니즘
- **2026 현실 채용 지도** — 범용 주력/틈새 전용/연구 계보 3층위 정리

## 인터랙티브 (본책 3종 + 별첨 2종)

1. **가속 배율 계산기** — α·γ·c 슬라이더 → 기대 토큰·가속·최적 γ
2. **거절 샘플링 데모** — 드래프트 q는 어설퍼도 누적 출력이 타깃 p로 수렴하는 것을 확인
3. 별첨: **MTP 사이클 플레이어**, **DFlash2 경로 선택기 데모**

## 기반 문헌

학회 논문(ICML/NeurIPS/ASPLOS/ICLR/ACL) 20여 편 + vLLM·SGLang 공식 문서 + 서베이 2편 —
본책 부록 B(44건)에서 각주 [n]과 연결됩니다. 대표: Leviathan(ICML'23)·Chen(DeepMind)·
EAGLE-1/2/3·Medusa·DeepSeek-V3 TR·SpecInfer·SpecExec·MagicDec·Inco DFlash2·DSpark(2607.05147)·AngelSpec.

## 사용 방법

`speculative-decoding-book.html`을 브라우저로 열기만 하면 됩니다(단일 파일·오프라인 동작).
별첨은 같은 폴더에 두면 본책 속 링크로 이동합니다.
