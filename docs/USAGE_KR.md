# 사용 가이드

## 설치

```bash
# 저장소 클론
git clone <repo-url>
cd agent-reliability-benchmark

# 의존성 설치
pip install -r requirements.txt

# 환경 설정
cp .env.example .env
# .env를 편집하고 OPENROUTER_API_KEY 추가
```

## 빠른 시작

### 전체 벤치마크 실행

```bash
# 모든 모드로 모든 시나리오 실행
python main.py

# 특정 시나리오 실행
python main.py --scenarios insurance

# 특정 모드 실행
python main.py --modes rag rag_fewshot

# 다른 모델 사용
python main.py --model anthropic/claude-3-opus

# 커스텀 출력 디렉토리
python main.py --output my_results/
```

### 단일 시나리오 실행

```bash
python examples/run_single_scenario.py
```

## 프로그래밍 방식 사용

### 기본 예제

```python
from experiments.runner import ExperimentRunner

# 러너 생성
runner = ExperimentRunner(
    model="anthropic/claude-3.5-sonnet",
    scenarios=["insurance", "itsm"]
)

# 모든 모드 실행
results = runner.run_all_modes()

# 저장 및 시각화
results.save("results/")
results.plot("results/")
```

### 단일 모드 실행

```python
from scenarios import insurance_scenario
from router import RAGFewshotRouter
from eval.evaluator import Evaluator

# 설정
router = RAGFewshotRouter(model="anthropic/claude-3.5-sonnet")
evaluator = Evaluator()

# 시나리오 실행
conversation_history = []
turn_results = []

for turn in insurance_scenario.turns:
    response = router.route(
        user_message=turn.user_message,
        conversation_history=conversation_history
    )
    
    turn_result = evaluator.evaluate_turn(turn, response)
    turn_results.append(turn_result)
    
    # 히스토리 업데이트
    conversation_history.append(...)

# 평가
scenario_result = evaluator.evaluate_scenario(
    insurance_scenario,
    turn_results,
    mode="rag_fewshot"
)

print(f"정확도: {scenario_result.accuracy:.2%}")
```

## 커스텀 콘텐츠 추가

### 커스텀 시나리오 추가

```python
from scenarios.base import Scenario, Turn, ExpectedCall

my_scenario = Scenario(
    name="my_workflow",
    description="커스텀 워크플로우",
    domain="custom",
    turns=[
        Turn(
            turn_number=1,
            user_message="무언가 하기",
            expected_call=ExpectedCall(
                decision="call",
                tool_name="my_tool",
                arguments={"param": "value"}
            )
        ),
        # ... 더 많은 턴
    ]
)

# 등록
from scenarios import SCENARIOS
SCENARIOS["my_workflow"] = my_scenario
```

### 커스텀 도구 추가

```python
from tools.catalog import Tool

my_tool = Tool(
    name="my_tool",
    description="유용한 작업 수행",
    domain="custom",
    parameters={
        "param1": "string",
        "param2": "number"
    },
    examples=["사용 예제"]
)

# 카탈로그에 추가
from tools.catalog import ToolCatalog
catalog = ToolCatalog()
catalog.tools[my_tool.name] = my_tool
```

### Few-Shot 예제 추가

```python
from retriever.example_store import Example, ExampleStore

store = ExampleStore()
store.add_example(Example(
    user_message="새 티켓 생성",
    tool_name="create_ticket",
    arguments={"priority": "high"},
    context="새 워크플로우 시작"
))
```

## 출력 파일

실행 후 `results/` 디렉토리 확인:

- `results.json`: 턴별 데이터가 포함된 상세 결과
- `summary.csv`: 요약 메트릭 테이블
- `turn_accuracy.png`: 턴별 정확도 곡선
- `overall_accuracy.png`: 전체 정확도 비교
- `max_turns.png`: 80% 임계값에서 최대 턴

## 테스트

```bash
# 테스트 실행
pytest tests/

# 특정 테스트 실행
pytest tests/test_evaluator.py

# 커버리지 포함
pytest --cov=. tests/
```

## 문제 해결

### API 키 문제

```bash
# 키가 설정되었는지 확인
echo $OPENROUTER_API_KEY

# 임시로 설정
export OPENROUTER_API_KEY="your-key"

# 영구적으로 설정 (~/.zshrc 또는 ~/.bashrc에 추가)
echo 'export OPENROUTER_API_KEY="your-key"' >> ~/.zshrc
```

### 모델을 찾을 수 없음

사용 가능한 모델 확인: https://openrouter.ai/models

### 낮은 정확도

- 도구 정의가 시나리오 예상과 일치하는지 확인
- 명확성을 위해 정책 문서 검토
- `config.py`에서 검색 파라미터 조정
- 다른 모델 시도
