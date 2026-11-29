# 9권 · LLM은 GPU에서 왜 느린가

[온라인 본책](https://hyuunnn.github.io/learn-llm/9-gpu-kernels/gpu-kernels-book.html) · [로컬 HTML](gpu-kernels-book.html) · [실습 코드](kernel_lab.py)

LLM의 한 스텝을 이루는 커널의 일을 살피고 GPU에서 병목을 찾습니다. CUDA 실행·메모리 계층과 GEMM의 산술 강도를 계산한 뒤, 퓨전·FlashAttention과 prefill·decode에 적용합니다. 후반부에서는 Nsight Systems 타임라인을 읽고 Nsight Compute의 메모리·연산 카운터로 가설을 검증하는 절차를 다룹니다.

- 0~3장 · 요청과 모델 스텝, 스레드·워프·SM, 워프당 메모리 섹터 계산, Roofline 계산기
- 4~5장 · 퓨전, online softmax, FlashAttention, KV를 읽는 decode 커널
- 6~7장 · 통신과 연산의 겹침, Nsight 실습, L2와 DRAM 병목을 구분하는 계산 예제
- 8~9장 · Apple M4 직접 측정, A100·H100·B200 공개 사례, 수정 전후 재측정

## PyTorch 실습

PyTorch가 설치된 환경에서 이 디렉터리로 이동해 실행합니다. 입력은 코드에서 생성합니다.

```sh
python3 kernel_lab.py --device cpu --case decode --trace decode-cpu.json
python3 kernel_lab.py --device mps
python3 kernel_lab.py --device cuda --case prefill --dtype float16
```

기본값은 FP32입니다. `--calls 1`을 쓰면 각 호출 뒤 완료를 기다린 구간을 잽니다. 기본값에서는 동기화로 감싼 12회 호출의 평균을 아홉 번 구해 중간값과 범위를 출력합니다. Apple M4에서 FP32 기본 실험을 두 번 실행했고, CPU에서 decode의 트레이스 내보내기를 검증했습니다. 본책의 NVIDIA 실습은 CUDA 환경에서 실행하며, 공개 논문의 수치는 각 원문에 연결했습니다.
