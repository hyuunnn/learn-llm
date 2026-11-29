# LLM 사전학습 — 시리즈 8권

[본책 열기 → pretraining-book.html](pretraining-book.html). 책의 그림과 브라우저 데모는 오프라인에서도 동작합니다.

| 장 | 주제 | 핵심 |
|---|---|---|
| 0 | 원문에서 업데이트까지 | 데이터에서 다음 토큰 예측과 가중치 업데이트로 |
| 1 | 학습 데이터 | 정제, 중복 제거, 도메인 비율과 집단 단위 분할 |
| 2 | 토크나이저 | UTF‑8, 바이트 BPE, 학습한 병합 규칙 적용 |
| 3 | 입력과 정답 | 한 칸 이동, 인과·손실 마스크, 문서 패킹 |
| 4 | 손실과 평가 | 교차 엔트로피, 토큰 가중 평균, PPL과 BPB |
| 5 | 옵티마이저와 시스템 | AdamW, 분산 경사, DDP와 FSDP2의 랭크당 메모리와 가중치 수명 |
| 6 | 스케일링 | 6ND 근사, Chinchilla와 배포 비용 |
| 7 | CPU 실습 | 합성 말뭉치, 작은 디코더, 바이트와 BPE의 실측 비교 |
| 8 | 재현과 진단 | 같은 체크포인트에서 재개하고 상태를 비교 |
| 부록 | 용어집과 참고자료 | 공개 강의·교재·논문·공식 문서 29건 |

## 실습 실행

이 디렉터리에서 PyTorch가 설치된 Python으로 [tiny_pretrain.py](tiny_pretrain.py)를 실행합니다. 기본 학습은 CPU에서 합성 문서를 자체 생성하며, 모델이나 데이터셋을 다운로드하지 않습니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install torch
python tiny_pretrain.py
python tiny_pretrain.py --merges 0
```

책의 수치는 arm64 Mac CPU, PyTorch 2.8.0, 스레드 2개, 시드 42에서 얻었습니다. 체크포인트 재개 실습은 [8장](pretraining-book.html#ch8)에 있습니다. 관련 권은 [2권의 디코더 구조](../2-transformer-a-z/transformer-a2z.html#ch1)와 [6권의 후학습](../6-reasoning-models/reasoning-book.html#ch1)입니다.
