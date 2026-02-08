# 아키텍처

## 개요

Agent Reliability Benchmark는 멀티턴 대화에서 LLM 도구 호출 정확도를 평가하기 위한 모듈식, 확장 가능한 프레임워크로 설계되었습니다.

## 구성 요소

### 1. 시나리오 (`scenarios/`)

예상 도구 호출이 포함된 멀티턴 대화 시나리오를 정의합니다.

- `base.py`: 핵심 데이터 모델 (Scenario, Turn, ExpectedCall)
- `insurance.py`: 보험 청구 처리 시나리오
- `itsm.py`: IT 서비스 관리 시나리오
- `support.py`: 고객 지원 시나리오
- `devops.py`: DevOps 배포 시나리오
- `analytics.py`: 데이터 분석 시나리오
- `finance.py`: 금융 결제 시나리오

**주요 클래스:**
- `Scenario`: 멀티턴 대화를 위한 컨테이너
- `Turn`: 예상 동작이 포함된 단일 대화 턴
- `ExpectedCall`: 예상 도구 이름 및 인자

### 2. 도구 (`tools/`)

도구 카탈로그 및 정책 관리.

- `catalog.py`: 도구 정의 및 레지스트리
- `policy.py`: 도구 사용 정책 및 가이드라인
- `association.py`: 도구 association 그래프

**주요 클래스:**
- `Tool`: 파라미터 및 예제가 포함된 도구 정의
- `ToolCatalog`: 모든 도구의 중앙 레지스트리
- `PolicyDocument`: 도구 사용을 위한 정책 문서
- `ToolAssociationGraph`: 도구 간 연관성 스코어링

### 3. 검색기 (`retriever/`)

도구, 정책 및 예제를 위한 RAG 검색 엔진.

- `simple_retriever.py`: 키워드 기반 검색
- `example_store.py`: Few-shot 예제 저장 및 검색

**주요 클래스:**
- `SimpleRetriever`: 도구/정책을 위한 키워드 매칭
- `ExampleStore`: Few-shot 예제 관리

### 4. 라우터 (`router/`)

다양한 모드를 위한 LLM 기반 라우팅 구현.

- `base.py`: 라우터 인터페이스 및 데이터 모델
- `prompt_router.py`: Prompt-only 기준선
- `policy_router.py`: 프롬프트 + 정책 문서
- `rag_router.py`: RAG 향상 라우팅
- `rag_fewshot_router.py`: RAG + few-shot 예제
- `rag_assoc_router.py`: RAG + association 후보
- `rag_fewshot_assoc_router.py`: RAG + few-shot + association

**주요 클래스:**
- `Router`: 추상 기본 클래스
- `RouterResponse`: 라우팅 결정 출력
- 모드별 구현

### 5. 평가 (`eval/`)

정확도 측정 및 메트릭.

- `evaluator.py`: 턴 및 시나리오 평가 로직

**주요 클래스:**
- `Evaluator`: 라우터 결정 평가
- `TurnResult`: 턴별 평가 결과
- `ScenarioResult`: 집계된 시나리오 메트릭

### 6. 실험 (`experiments/`)

실험 오케스트레이션 및 결과 관리.

- `runner.py`: 모드 및 시나리오에 걸쳐 실험 실행

**주요 클래스:**
- `ExperimentRunner`: 벤치마크 실행 오케스트레이션
- `ExperimentResults`: 결과 저장 및 시각화

## 데이터 흐름

```
사용자 메시지
    ↓
라우터 (모드별 컨텍스트 포함)
    ↓
RouterResponse (결정, 도구, 인자, 신뢰도)
    ↓
평가자 (예상과 비교)
    ↓
TurnResult (정확성 메트릭)
    ↓
ScenarioResult (집계된 메트릭)
    ↓
ExperimentResults (모드 간 비교)
```

## 확장 지점

### 새 시나리오 추가

1. `scenarios/`에 시나리오 생성
2. 예상 호출이 포함된 턴 정의
3. `scenarios/__init__.py`에 등록

### 새 도구 추가

1. `tools/catalog.py`에 도구 정의
2. `ToolCatalog._load_default_tools()`에 추가
3. 필요한 경우 정책 문서 업데이트

### 새 라우터 모드 추가

1. `router/`에서 `Router` 서브클래스 생성
2. `route()` 메서드 구현
3. `config.MODES`에 등록

### 검색 개선

1. `SimpleRetriever`를 임베딩 기반 검색으로 교체
2. 의미적 유사도 스코어링 구현
3. 재순위 로직 추가

## 설정

`config.py`의 모든 설정:
- API 설정
- 검색 파라미터
- 평가 임계값
- 실험 모드
