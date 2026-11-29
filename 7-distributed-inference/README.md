# 분산 추론 — 시리즈 7권

**[본책 열기 → distributed-inference-book.html](distributed-inference-book.html)**. 그림과 계산 데모는 오프라인에서도 동작합니다.

| 장 | 주제 | 핵심 |
|---|---|---|
| 0 | 병렬화 지도 | TP·PP·DP·EP·DCP가 나누는 축과 데이터 이동 |
| 1 | 랭크별 메모리 | 가중치·KV·실행 여유, 동시 요청 용량 계산기 |
| 2 | 텐서 병렬 | 열/행 행렬 분할, AllReduce, GQA의 KV 헤드 복제 |
| 3 | GPU 간 통신 | 집단 연산, 링 지연·송신량 데모, NVLink와 노드 간 경로 |
| 4 | 파이프라인 병렬 | 층 배치, 버블 타임라인, 두 노드의 TP8과 TP4 × PP2 통신 비교 |
| 5 | DP와 EP | 독립 복제본 라우팅, MoE dispatch·combine과 부하 쏠림 |
| 6 | 디코드 문맥 병렬 | KV 분할과 softmax 병합을 검증하는 파이썬 예제 |
| 7 | 벤치마크 | 토폴로지, 집단 통신과 랭크 간 대기, 엔진 타임라인, 서비스 지연 |
| 8 | 8-GPU 비교와 공개 실측 | 70B급 용량 계산, A100 8장의 부하별 결과, GB10의 요청별 goodput |
| 부록 | 용어집과 참고문헌 | 원 논문·공식 문서·실측 보고서 21건 |

메모리와 통신 계산은 명시된 가정을 사용합니다. 서비스 지연을 측정하는 명령은 NVIDIA GPU와 실행 엔진이 있는 환경에서 사용합니다.
[공개 실측 사례](distributed-inference-book.html#ch8-measured)는 외부 측정 결과를 원래 조건과 함께 정리했습니다.

관련 내용은 [3권 8장 · 엔진 메모리 설정](../3-kv-cache-optimization/kv-cache-book.html#ch8), [5권 4장 · P/D 분리](../5-serving/serving-book.html#ch4), [6권 8장 · 롤아웃 워커](../6-reasoning-models/reasoning-book.html#ch8)에서 이어집니다.
