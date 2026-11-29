# learn-llm — LLM 구조·기술 학습 시리즈

트랜스포머의 정의부터 2026년 최신 구조 진화, 추론 최적화 기술까지 —
**브라우저에서 바로 읽는 인터랙티브 HTML 학습서**를 한 권씩 쌓아가는 학습 저장소입니다.

외부 라이브러리 없이 단일 HTML 파일로 완결되어 있어 **클릭해서 열기만 하면 동작**합니다
(웹폰트는 온라인일 때만 로드되며, 오프라인에서는 시스템 폰트로 대체).

**🌐 온라인에서 바로 읽기: <https://hyuunnn.github.io/learn-llm/>** (GitHub Pages)

---

## 📚 시리즈

### 시리즈 1권 · [투기적 디코딩 완전 정복](1-speculative-decoding/speculative-decoding-book.html)
LLM이 왜 한 토큰씩 생성하는지(메모리 병목)부터, 무손실을 보장하는 수정된 거절 샘플링의 수학,
4대 방법론 계열(드래프트 모델/draft-free/헤드·MTP/EAGLE), 후속 드래프터(DFlash2·DSpark·DFly2),
vLLM 실전 적용까지. **별첨 detail-drafters.html**에는 MTP·DFlash2·DSpark·DFly2의 내부 동작을
그림·인터랙티브로 해설합니다. 자세한 소개: [1-speculative-decoding/README.md](1-speculative-decoding/README.md)

### 시리즈 2권 · [트랜스포머 A-Z](2-transformer-a-z/transformer-a2z.html)
Attention의 정의 한 줄(2017)에서 2026년 구조 진화까지를 **6개 축**(어텐션/위치/FFN·MoE/정규화/
깊이·반복/토큰 예측)으로 정리합니다. RoPE·GQA·MLA·SwiGLU·MoE·하이브리드 SSM·루프 트랜스포머
(Inkling-2-Mini)·네이티브 스파스까지 — "어떤 모델이 어떤 구조를 채택했고 왜 바뀌었나"의 서사.
자세한 소개: [2-transformer-a-z/README.md](2-transformer-a-z/README.md)

### 시리즈 3권 · [KV 캐시 & 어텐션 최적화](3-kv-cache-optimization/kv-cache-book.html)
LLM 추론의 진짜 메모리 병목인 **KV 캐시를 다섯 계층으로 절약**하는 책 — 어텐션 구조(GQA·MLA),
PagedAttention, prefix caching, KV 양자화(FP8·KIVI·FP4), 희소화·퇴출(StreamingLLM·H2O·SnapKV·
Quest·NSA)까지, P/D 분리·KV 스토어(Mooncake) 등의 서빙 구조를 다룹니다.
인터랙티브 3종(KV 계산기·페이징 데모·prefix 히트 데모). 자세한 소개: [3-kv-cache-optimization/README.md](3-kv-cache-optimization/README.md)

### 시리즈 4권 · [양자화 완전 정복](4-quantization/quantization-book.html)
**가중치(weights) 양자화** 전용 책(3권 5장의 KV와 구별) — 수치 표현의 원리(비트·스케일·격자),
RTN의 한계, GPTQ(오차 보상)·AWQ(활성 인식), 아웃라이어 전쟁(LLM.int8·SmoothQuant·회전),
FP8·MXFP4·NVFP4 포맷, QAT·BitNet 1.58비트, 커널·서빙 실전(Marlin·GGUF·QLoRA)까지.
인터랙티브 3종(양자화 시뮬레이터·메모리 계산기·배치별 가속 데모). 자세한 소개: [4-quantization/README.md](4-quantization/README.md)

### 시리즈 5권 · [서빙 시스템 심화](5-serving/serving-book.html)
여러 요청이 GPU를 나눠 쓰는 법을 다룹니다. Continuous batching(Orca)과 chunked prefill(Sarathi-Serve)부터
선점·공정성, P/D 분리의 용량 산정과 KV 인식 라우팅(llm-d·Dynamo), 지연 목표에 맞춘 goodput 측정까지.
인터랙티브 2종(continuous batching 타임라인·chunked prefill 시뮬레이터). 자세한 소개: [5-serving/README.md](5-serving/README.md)

### 시리즈 6권 · [추론 모델은 어떻게 만들어지나](6-reasoning-models/reasoning-book.html)
SFT·DPO·검증 가능한 보상(RLVR)부터 GRPO 계산, DeepSeek-R1의 후학습과 증류,
요청마다 더 생성하거나 검증하는 test-time compute까지 다룹니다.
심화편에는 정책 경사 유도, 롤아웃 확률 보정, 검증기의 오류, 추론 평가 설계를 담았습니다.
인터랙티브 4종과 GPU 없이 실행하는 채점·통계 예제를 포함합니다.
자세한 소개: [6-reasoning-models/README.md](6-reasoning-models/README.md)

### 시리즈 7권 · [분산 추론](7-distributed-inference/distributed-inference-book.html)
가중치·KV 캐시를 여러 GPU에 나누는 방법을 다룹니다. TP의 집단 통신, PP의 버블, DP 복제,
MoE의 전문가 병렬, DCP의 softmax 병합을 계산 예제로 설명합니다. 같은 GPU 여덟 장에서
TP·PP·DP를 비교하는 측정 절차, A100 8장의 공개 실측 사례와 인터랙티브 2종을 포함합니다.
자세한 소개: [7-distributed-inference/README.md](7-distributed-inference/README.md)

### 시리즈 8권 · [LLM 사전학습](8-pretraining/pretraining-book.html)
원문 정제와 바이트 BPE부터 입력·정답 마스크, 교차 엔트로피, 옵티마이저와 계산 예산까지 이어갑니다.
CPU에서 소형 디코더를 학습하는 독립 실습, 바이트와 BPE의 비교, 체크포인트 재개 검증을 포함합니다.
자세한 소개: [8-pretraining/README.md](8-pretraining/README.md)

### 시리즈 9권 · [LLM은 GPU에서 왜 느린가](9-gpu-kernels/gpu-kernels-book.html)
GPU의 스레드와 메모리부터 GEMM, Roofline, FlashAttention까지 살펴봅니다.
Nsight Systems 타임라인에서 병목 구간을 고르고 Nsight Compute로 커널 내부를 읽는 절차,
Apple M4에서 반복한 PyTorch 측정과 A100·H100·B200의 공개 사례를 담았습니다.
자세한 소개: [9-gpu-kernels/README.md](9-gpu-kernels/README.md)

### 시리즈 10권 · [LLM은 어떻게 문서를 찾아 답하나](10-rag/rag-book.html)
검색 증강 생성(RAG)의 문서 청킹과 BM25·임베딩부터 순위 결합, 재랭킹, 인용 검증까지 다룹니다.
한국어 가상 문서로 BM25·E5·RRF를 직접 비교하고 검색의 실패와 컨텍스트 예산에서의 누락을 추적합니다.
인터랙티브 3종과 CPU용 실습을 포함합니다. 자세한 소개: [10-rag/README.md](10-rag/README.md)

### 시리즈 11권 · [LLM은 어떻게 도구를 쓰고 일을 끝내나](11-agents/agents-book.html)
OpenCode·Codex·Claude Code·DeepSeek Harness·Pi를 사례로 실행 루프, 세션, 권한과 확장 구조를 비교합니다.
격리된 미니 저장소의 오프라인 실습은 한 줄 버그를 고치며 인자 오류, 타임아웃, 동시 수정과 검증 실패를 재현합니다.
비교편은 공개 소스와 문서를 따라가며 직접 에이전트를 만들 때 참고할 부분을 짚습니다.
자세한 소개: [11-agents/README.md](11-agents/README.md)

### 심화 예제 바로 읽기

- **6권** · [GRPO와 DAPO의 길이별 가중치](6-reasoning-models/reasoning-book.html#grpo-token-weight), [클리핑 데모](6-reasoning-models/reasoning-book.html#clip-demo)
- **7권** · [두 노드의 TP·PP 통신 계산](7-distributed-inference/distributed-inference-book.html#two-node-topology), [랭크 간 대기 진단](7-distributed-inference/distributed-inference-book.html#collective-arrival-skew)
- **8권** · [FSDP2의 랭크당 메모리와 가중치 수명](8-pretraining/pretraining-book.html#fsdp-memory-ledger)
- **9권** · [워프가 요청하는 메모리 섹터](9-gpu-kernels/gpu-kernels-book.html#warp-sector-math), [계층별 Roofline으로 L2 병목 찾기](9-gpu-kernels/gpu-kernels-book.html#hierarchical-roofline-example)
- **10권** · [한국어 질문 재작성·분할 검색 실습](10-rag/rag-book.html#query-split-lab)
- **11권** · [프로세스가 종료된 뒤에도 중복 쓰기를 막는 SQLite 실습](11-agents/agents-book.html#durable-tool-retry)

---

## 📁 저장소 구조

```
learn-llm/
├── 1-speculative-decoding/
│   ├── speculative-decoding-book.html   # 시리즈 1권 본책
│   ├── detail-drafters.html             # 별첨: 핫한 드래프터 4종 내부 동작 시각 해설
│   └── README.md                        # 1권 소개·구성
├── 2-transformer-a-z/
│   ├── transformer-a2z.html             # 시리즈 2권 본책
│   └── README.md                        # 2권 소개·구성
├── 3-kv-cache-optimization/
│   ├── kv-cache-book.html               # 시리즈 3권 본책
│   └── README.md                        # 3권 소개·구성
├── 4-quantization/
│   ├── quantization-book.html           # 시리즈 4권 본책
│   └── README.md                        # 4권 소개·구성
├── 5-serving/
│   ├── serving-book.html                # 시리즈 5권 본책
│   └── README.md                        # 5권 소개·구성
├── 6-reasoning-models/
│   ├── reasoning-book.html              # 시리즈 6권 본책
│   └── README.md                        # 6권 소개·구성
├── 7-distributed-inference/
│   ├── distributed-inference-book.html  # 시리즈 7권 본책
│   └── README.md                        # 7권 소개·구성
├── 8-pretraining/
│   ├── pretraining-book.html            # 시리즈 8권 본책
│   ├── tiny_pretrain.py                 # CPU용 미니 사전학습 실습
│   └── README.md                        # 8권 소개·구성
├── 9-gpu-kernels/
│   ├── gpu-kernels-book.html            # 시리즈 9권 본책
│   ├── kernel_lab.py                    # CPU·Apple GPU·CUDA 연산 측정
│   └── README.md                        # 9권 소개·실행 방법
├── 10-rag/
│   ├── rag-book.html                    # 시리즈 10권 본책
│   ├── rag_lab.py                       # 한국어 검색·컨텍스트 선택 실습
│   └── README.md                        # 10권 소개·실행 방법
├── 11-agents/
│   ├── agents-book.html                 # 시리즈 11권 본책
│   ├── agent_lab.py                     # 코딩 에이전트 루프 오프라인 실습
│   └── README.md                        # 11권 소개·실행 방법
└── README.md                            # 이 파일 (저장소 인덱스)
```

## 🎯 학습 순서 추천

```
2권 1~2장 (트랜스포머 정의·디코더 전용 — 전 시리즈의 배경 지식)
  → 1권 1~3장 (왜 느린가 + 무손실 수학)
  → 3권 1~3장 (KV 캐시 원론 + PagedAttention)
  → 1권 4~7장 (방법론) ↔ 2권 3~6장 (구조 축별 심화)
  → 3권 4~6장 (재사용·양자화·희소) ↔ 2권 8장 (하이브리드·네이티브 스파스)
  → 3권 7~9장 (P/D 분리·실전·정리) ↔ 1권 8~9장 (최신 동향·실전)
  → 4권 1~7장 (양자화 원리·방법론·포맷) — 3권 5장(KV 양자화)을 읽었다면 대비가 완성
  → 4권 8~9장 (커널·서빙 실전·정리)
  → 5권 전체 (continuous batching·chunked prefill·P/D 스케줄링) — 3권 7장의 시스템 관점 확장
  → 6권 전체 (추론 모델의 후학습과 토큰 예산) — 2권 1장의 디코더와 5권 6장의 측정에서 이어짐
  → 7권 전체 (분산 추론의 메모리·통신·측정) — 3권과 5권을 읽은 뒤에도 바로 시작할 수 있음
  → 8권 전체 (원문에서 베이스 모델까지) — 처음 학습하는 흐름은 2권 다음, 6권 전에 읽어도 좋음
  → 9권 전체 (커널 성능과 프로파일링) — 3권의 어텐션, 5권의 지연, 7권의 타임라인에서 이어짐
  → 10권 전체 (문서 기반 RAG 애플리케이션) — 검색과 평가가 필요할 때 바로 시작 가능
  → 11권 전체 (코딩 에이전트와 도구 호출) — 10권의 외부 정보 활용을 실행과 결과 검증으로 확장
```

열한 권은 서로 링크로 연결되어 있습니다 — 1권 6.3절(DSpark·DFly2)은 2권 7장의 채택 지도와,
2권 9장(Inkling의 DSpark 내장)은 1권의 DSpark 해설과, 3권 5장(양자화×투기 디코딩)은 1권의
검증·수용률 이론과, 4권의 가중치 양자화는 3권 5장의 KV 양자화와 연결됩니다.
5권 4장은 3권 7장의 P/D 분리를 풀 규모 산정과 요청 배정으로 이어갑니다.
6권 5~6장은 더 많은 후보를 생성·검증할 때 3권의 캐시와 5권의 지연 측정이 어떻게 연결되는지 설명합니다.
7권은 한 모델 복제본의 가중치와 KV를 GPU 랭크에 배치하고 GPU 간 통신까지 측정합니다.
8권은 2권의 디코더 구조와 6권의 후학습 사이에서 베이스 가중치가 학습되는 과정을 다룹니다.
9권은 7권에서 읽은 연산·통신 타임라인을 이어서 GPU 커널의 메모리와 실행 카운터를 살핍니다.
10권은 5권과 9권의 시간 측정을 검색·재랭킹·생성에 적용하고, 필요한 원문이 답변에 쓰였는지 검증합니다.
11권은 도구가 환경을 읽고 수정하는 상황에서 권한, 실패 복구, 작업의 완료 조건을 다룹니다.
