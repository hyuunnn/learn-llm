# 11권 · LLM은 어떻게 도구를 쓰고 일을 끝내나

[온라인 본책](https://hyuunnn.github.io/learn-llm/11-agents/agents-book.html) · [로컬 HTML](agents-book.html) · [실습 코드](agent_lab.py)

OpenCode·Codex·Claude Code·DeepSeek Harness·Pi를 사례로 코딩 에이전트의 실행 구조를 읽습니다. 모델이 다음 도구를 고른 뒤 실행기가 검증하는 조건과, 수정의 결과를 어떻게 평가하는지 확인합니다.

- 0~3장 · 에이전트 루프, 실제 제품 비교, 도구 계약, 저장소 수정과 테스트
- 4~7장 · 컨텍스트와 재개, 권한, MCP·스킬·훅, 타임아웃과 재시도
- 8~10장 · 평가 벤치마크, 코딩 실습, 병렬 작업과 실행 관측
- 11~12장 · 다섯 하네스에서 모델 요청, 도구 결과, 승인·취소, 기록·재개가 이어지는 실제 코드 경로와 SDK 계약. 자체 하네스의 상태 계약과 병렬 검증 실험 포함. [비교편](agents-book.html#ch11)

## 오프라인 실습

Python 3.9 이상과 표준 라이브러리를 사용합니다. 규칙으로 동작하는 모의 모델이 임시 작업 디렉터리에서 소스를 읽고, 파일을 수정하고, 실제 테스트를 실행합니다. 결과에는 도구 호출 ID, 상태, 관찰값과 별도 검증 결과가 담깁니다.

```sh
python3 agent_lab.py --all
python3 agent_lab.py --scenario timeout_after
python3 agent_lab.py --scenario weak_tests
python3 agent_lab.py --verify-order
python3 agent_lab.py --durable
```

`--durable`은 별도 프로세스를 SQLite 커밋 전후에 실제로 종료하고, 새 연결에서 잔액과 영수증을 조회한 뒤 같은 키로 재시도합니다. [12.7절](agents-book.html#durable-tool-retry)

같은 과제를 실제 코딩 에이전트에서 시험할 때는 새 디렉터리에 시작 파일을 만듭니다. 생성된 과제 설명은 `TASK.md`에 있습니다.

```sh
python3 agent_lab.py --export ./order-exercise
cd order-exercise
python3 -m unittest discover
```

시작 파일의 수량 테스트는 실패해야 합니다. 수정 후에는 기존 단일 행 테스트와 여러 행, 빈 주문, 수량 0도 함께 확인합니다. 본책의 실행 결과는 오프라인 실습 결과입니다.
