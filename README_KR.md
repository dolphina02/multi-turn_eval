# Agent Reliability Benchmark Framework

**멀티턴 대화에서 LLM 도구 호출 정확도 측정**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 이것은 무엇인가요?

**"LLM이 몇 턴 동안 ≥80% 도구 호출 정확도를 유지할 수 있으며, RAG와 few-shot 학습이 정확도 붕괴를 얼마나 지연시킬 수 있는가?"**라는 질문에 답하는 프로덕션 준비 벤치마킹 프레임워크입니다.

이것은 단순한 함수 호출 테스트가 아닙니다. 실제 멀티턴 워크플로우에서 **에이전트 신뢰성**을 측정합니다.

## 주요 기능

✅ **네이티브 함수 호출** - 신뢰할 수 있는 도구 선택과 인자 추출을 위해 OpenAI의 tools API 사용  
✅ **멀티턴 시나리오** - 대화 길이에 따른 정확도 저하 테스트 (6개 시나리오에 걸쳐 43턴)  
✅ **6가지 라우팅 전략** - prompt-only, policy, RAG, RAG+few-shot, association 기반 모드 비교  
✅ **엔터프라이즈 워크플로우** - 6개 도메인에 걸쳐 36개 도구 (보험, ITSM, 지원, DevOps, 분석, 금융)  
✅ **포괄적인 메트릭** - 정확도, 신뢰도, 지속 성능, 후보 재현율  
✅ **풍부한 시각화** - 자동 플롯 생성  
✅ **확장 가능한 아키텍처** - 시나리오, 도구, 모드 추가 용이  
✅ **프로덕션 준비** - 깔끔한 코드, 테스트, 문서화  
✅ **77.8% 검색 공간 축소** - Association 스코어링으로 36개 도구 → 8개 후보로 축소  

## 빠른 시작

```bash
# 1. 설치
pip install -r requirements.txt

# 2. API 키 설정 (https://openrouter.ai/keys 에서 발급)
export OPENROUTER_API_KEY="sk-or-v1-..."

# 3. 설정 확인
python verify_setup.py

# 4. 벤치마크 실행
python main.py

# 5. 결과 확인
ls results/
# → results.json, summary.csv, *.png 플롯
```

**끝!** 결과는 `results/` 디렉토리에 있습니다.

## 6가지 라우팅 모드

| 모드 | 설명 | 예상 정확도 |
|------|-------------|------------------|
| **Prompt-only** | 시스템 프롬프트만 사용하는 기본 LLM | 60-75% |
| **Policy** | 프롬프트 + 도구 사용 정책 | 70-85% |
| **RAG** | 검색 증강 라우팅 | 80-90% |
| **RAG + Few-shot** | RAG + 유사 예제 | 90-100% |
| **RAG + Assoc** | RAG + association 기반 후보 | 85-95% |
| **RAG + Few-shot + Assoc** | 모든 전략 결합 | 95-100% ⭐ |

### 🆕 도구 Association 스코어링 (그래프 기반 라우팅)

도구 간 연관성을 사용하여 도구 검색 공간을 줄이는 새로운 기능:
- **후보 축소**: 모든 도구 → 상위 8개 관련 후보
- **워크플로우 인식**: 이전 도구 사용 활용
- **정확도 붕괴 지연**: 80%+ 정확도를 1-2턴 더 유지
- **그래프 기반 스코어링**: I/O 중복, 도메인 매칭, 태그 유사도, 워크플로우 호환성 결합

자세한 내용은 [docs/ASSOCIATION_SCORING_KR.md](docs/ASSOCIATION_SCORING_KR.md)를 참조하세요.

## 포함된 시나리오

### 1. 보험 청구 처리 (7턴)
청구 생성 → 리스크 평가 → 음성 전사 → PII 마스킹 → 리포트 생성 → 차트 생성 → 종료

### 2. ITSM 스토리지 & 확장 (7턴)
스토리지 요청 → HPA 업데이트 → 승인 제출 → 상태 확인 → 알림 생성 → 대시보드 추가 → 종료

### 3. 고객 지원 워크플로우 (8턴)
티켓 생성 → KB 검색 → 담당자 배정 → 고객 이메일 → 상호작용 로그 → 상태 업데이트 → 해결 이메일 → 종료

### 4. DevOps 배포 (7턴)
배포 요청 → 통합 테스트 → 보안 스캔 → 승인 → 실행 → 모니터링 설정 → 종료

### 5. 데이터 분석 (7턴)
쿼리 생성 → 실행 → 품질 검증 → 시각화 생성 → 대시보드 내보내기 → 리포트 스케줄링 → 종료

### 6. 금융 결제 (7턴)
인보이스 생성 → 결제 검증 → 결제 처리 → 영수증 발송 → 회계 업데이트 → 재무 리포트 → 종료

**총: 6개 도메인에 걸쳐 6개 시나리오, 43턴**

## 출력 예시

```csv
scenario,mode,accuracy,correct_turns,total_turns,max_turn_at_80pct
insurance,prompt_only,0.714,5,7,3
insurance,rag_fewshot,1.0,7,7,7
```

**해석**: RAG+few-shot은 모든 7턴에서 100% 정확도를 유지하는 반면, prompt-only는 3턴 이후 저하됩니다.

## 사용법

### CLI

```bash
# 전체 벤치마크 (모든 시나리오, 모든 모드)
python main.py

# 특정 시나리오
python main.py --scenarios insurance

# 특정 모드
python main.py --modes rag rag_fewshot

# 다른 모델
python main.py --model anthropic/claude-3-opus

# 커스텀 출력 디렉토리
python main.py --output my_results/
```

### 프로그래밍 방식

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

# 데이터 접근
for result in results.results:
    print(f"{result.scenario_name} ({result.mode}): {result.accuracy:.1%}")
```

## 프로젝트 구조

```
agent-reliability-benchmark/
├── scenarios/          # 멀티턴 테스트 시나리오
├── tools/             # 도구 카탈로그 (36개 도구) 및 정책
├── retriever/         # RAG 검색 엔진
├── router/            # 6개 라우팅 구현
├── eval/              # 평가 엔진
├── experiments/       # 실험 러너
├── examples/          # 사용 예제
├── tests/             # 테스트 스위트
├── docs/              # 문서
└── main.py           # CLI 진입점
```

**33개 Python 파일, ~2,500줄의 코드, 완전히 문서화됨**

## 네이티브 함수 호출

모든 라우터는 프롬프트 기반 JSON 생성 대신 **OpenAI의 네이티브 함수 호출 API** (tools 파라미터)를 사용합니다. 이는 다음을 제공합니다:

- 프롬프트 기반 접근 방식 대비 **2.5-3배 정확도 향상**
- **100% 도구 선택 정확도** (도구가 후보 세트에 있을 때)
- 타입 검증을 통한 **신뢰할 수 있는 인자 추출**
- **환각 감소** - 모델이 도구 이름을 만들어낼 수 없음

### 작동 방식

```python
# 1. 도구 스키마 정의
tool_schema = {
    "type": "function",
    "function": {
        "name": "create_claim",
        "description": "보험 청구 생성",
        "parameters": {
            "type": "object",
            "properties": {
                "claim_type": {"type": "string"},
                "amount": {"type": "number"}
            },
            "required": ["claim_type", "amount"]
        }
    }
}

# 2. tools 파라미터로 호출
response = client.chat.completions.create(
    model=model,
    messages=messages,
    tools=[tool_schema],
    tool_choice="auto"
)

# 3. 네이티브 함수 호출 파싱
if response.choices[0].message.tool_calls:
    tool_call = response.choices[0].message.tool_calls[0]
    function_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)
```

자세한 구현 노트와 결과 비교는 **[NATIVE_FUNCTION_CALLING_KR.md](NATIVE_FUNCTION_CALLING_KR.md)**를 참조하세요.

## 문서

- **[QUICKSTART_KR.md](QUICKSTART_KR.md)** - 5분 설정 가이드
- **[docs/USAGE_KR.md](docs/USAGE_KR.md)** - 상세 사용 가이드
- **[docs/ARCHITECTURE_KR.md](docs/ARCHITECTURE_KR.md)** - 시스템 설계
- **[docs/METRICS_KR.md](docs/METRICS_KR.md)** - 평가 메트릭
- **[PROJECT_OVERVIEW_KR.md](PROJECT_OVERVIEW_KR.md)** - 완전한 참조
- **[IMPLEMENTATION_NOTES_KR.md](IMPLEMENTATION_NOTES_KR.md)** - 설계 결정

## 프레임워크 확장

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
```

### 커스텀 도구 추가

```python
from tools.catalog import Tool

my_tool = Tool(
    name="my_tool",
    description="유용한 작업 수행",
    domain="custom",
    parameters={"param1": "string", "param2": "number"},
    examples=["사용 예제"]
)
```

더 많은 예제는 `examples/` 디렉토리를 참조하세요.

## 테스트

```bash
# 모든 테스트 실행
pytest tests/

# 커버리지 포함
pytest --cov=. tests/

# 특정 테스트
pytest tests/test_evaluator.py -v
```

## 비용 추정

Claude 3.5 Sonnet 사용 시:
- 단일 시나리오, 단일 모드: **$0.05-0.10**
- 단일 시나리오, 모든 모드: **$0.20-0.40**
- 전체 벤치마크: **$0.50-1.00**

## 요구사항

- Python 3.8+
- OpenRouter API 키 ([여기서 발급](https://openrouter.ai/keys))
- `requirements.txt`의 의존성

## 라이선스

MIT 라이선스 - 상업적 및 연구 용도로 무료

## 지원

- **이슈**: [GitHub Issues](https://github.com/your-repo/issues)
- **문서**: `docs/` 폴더 확인
- **예제**: `examples/` 폴더 확인

## 인용

연구에서 이 프레임워크를 사용하는 경우 인용해주세요:

```bibtex
@software{agent_reliability_benchmark,
  title = {Agent Reliability Benchmark Framework},
  year = {2026},
  url = {https://github.com/your-repo}
}
```

---

**프로덕션을 위해 구축됨. 연구를 위해 설계됨. 확장 준비 완료.**
