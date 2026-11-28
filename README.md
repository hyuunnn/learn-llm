# 투기적 디코딩 완전 정복 (Speculative Decoding — Complete Guide)

LLM 추론 가속 기술인 **투기적 디코딩(Speculative Decoding)**을 기초 전공 지식부터 최신 연구까지
한 권으로 정리한 인터랙티브 HTML 책입니다.

## 사용 방법

`speculative-decoding-book.html` 파일을 브라우저로 열기만 하면 됩니다.
단일 파일로 완결되어 있어(외부 JS 라이브러리 없음) 오프라인에서도 동작합니다.
(웹폰트는 온라인일 때만 로드되며, 오프라인에서는 시스템 폰트로 대체됩니다.)

## 구성

- **제1장** LLM은 왜 한 토큰씩 말하는가 — 자기회귀, KV 캐시, 메모리 병목, 샘플링
- **제2장** '투기'라는 아이디어의 탄생 — CPU 분기 예측과의 대응, draft-then-verify 프레임워크
- **제3장** 무손실의 수학 — 수정된 거절 샘플링 증명, 수용률 α, 속도 공식 + **인터랙티브 시뮬레이터 2종**
- **제4장** 드래프트 모델의 세계 — SpS·DistillSpec·BiLD·SpecInfer(트리 어텐션)·SpecExec
- **제5장** 드래프트 모델 없이 — PLD·REST·Suffix Decoding·Lookahead·Draft&Verify·LayerSkip·Kangaroo
- **제6장** 모델에 드래프터를 심다 — Medusa, DeepSeek-V3 MTP, DFlash/DSpark
- **제7장** 피처 공간의 투기 — EAGLE 1/2/3
- **제8장** 최신 동향 — 동적 드래프트 길이, 추론 모델 시대, 배치 상호작용, 비판론
- **제9장** 실전 — vLLM `speculative_config`, 수용 지표(τ) 측정, 의사결정 트리
- **제10장 + 부록** 정리·FAQ·용어집·참고문헌 44건

그림 17종(전부 인라인 SVG), 시뮬레이터 2종(가속 배율 계산기, 거절 샘플링 데모) 수록.

## 기반 문헌

학회 논문 20여 편(ICML/NeurIPS/ASPLOS/ICLR/ACL), vLLM·SGLang 공식 문서, 서베이 2편.
전체 목록은 책 부록 B 참조 — 본문 각주 [n]이 참고문헌과 연결됩니다.

## 참고

- vLLM 문서: https://docs.vllm.ai/en/stable/features/speculative_decoding/
- EAGLE 저장소: https://github.com/SafeAILab/EAGLE
- 논문 컬렉션: https://github.com/hemingkx/SpeculativeDecodingPapers
