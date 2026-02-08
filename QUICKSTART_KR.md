# 빠른 시작 가이드

5분 안에 시작하세요.

## 1. 의존성 설치

```bash
pip install -r requirements.txt
```

## 2. API 키 설정

```bash
# https://openrouter.ai/keys 에서 키 발급
export OPENROUTER_API_KEY="sk-or-v1-..."

# 또는 영구적으로 설정하려면 셸 프로필에 추가
echo 'export OPENROUTER_API_KEY="sk-or-v1-..."' >> ~/.zshrc
```

## 3. 설정 확인

```bash
python verify_setup.py
```

예상 출력:
```
✓ Dependencies
✓ Imports
✓ Scenarios
✓ Tools
✓ Policies
✓ Examples
✓ Configuration
```

## 4. 첫 벤치마크 실행

### 옵션 A: 전체 벤치마크 (모든 모드)

```bash
python main.py
```

이것은 모든 6개 모드에 걸쳐 두 시나리오(보험 + ITSM)를 실행합니다:
- prompt_only
- policy_only
- rag
- rag_fewshot
- rag_assoc
- rag_fewshot_assoc

**시간:** ~5-10분
**비용:** ~$0.50-1.00 (모델에 따라)

### 옵션 B: 빠른 테스트 (단일 모드)

```bash
python main.py --scenarios insurance --modes rag_fewshot
```

**시간:** ~1-2분
**비용:** ~$0.10-0.20

### 옵션 C: 단일 시나리오 예제

```bash
python examples/run_single_scenario.py
```

**시간:** ~30초
**비용:** ~$0.05

## 5. 결과 확인

```bash
ls results/
```

다음을 찾을 수 있습니다:
- `results.json` - 턴별 상세 결과
- `summary.csv` - 요약 메트릭 테이블
- `turn_accuracy.png` - 정확도 곡선
- `overall_accuracy.png` - 모드 비교
- `max_turns.png` - 지속 정확도

### 요약 보기

```bash
cat results/summary.csv
```

예시 출력:
```csv
scenario,mode,accuracy,correct_turns,total_turns,max_turn_at_80pct,avg_confidence
insurance,prompt_only,0.714,5,7,3,0.82
insurance,policy_only,0.857,6,7,5,0.87
insurance,rag,0.857,6,7,6,0.89
insurance,rag_fewshot,1.0,7,7,7,0.94
```

### 플롯 보기

```bash
open results/turn_accuracy.png
open results/overall_accuracy.png
```

## 6. 결과 해석

### 주요 메트릭

**정확도**: 올바른 도구 + 인자를 가진 턴의 비율
- 1.0 = 완벽 (100%)
- 0.8 = 좋음 (80%)
- < 0.7 = 개선 필요

**80%에서의 최대 턴**: ≥80% 정확도를 유지한 턴 수
- 높을수록 = 더 나은 지속 성능
- 7/7 = 전체적으로 완벽
- 3/7 = 3턴 이후 저하

**평균 신뢰도**: 모델이 얼마나 확신했는지
- > 0.9 = 매우 확신
- 0.7-0.9 = 적당히 확신
- < 0.7 = 불확실

### 예상 결과

**Prompt-only**: 60-75% 정확도, 3-4턴 후 저하
**Policy-only**: 70-85% 정확도, 4-5턴 후 저하
**RAG**: 80-90% 정확도, 5-6턴 후 저하
**RAG + Few-shot**: 90-100% 정확도, 전체적으로 유지

## 7. 다음 단계

### 자신만의 시나리오 추가

```bash
# 예제 복사
cp examples/add_custom_scenario.py my_scenario.py

# 워크플로우 정의를 위해 편집
# 그런 다음 실행
python my_scenario.py
```

### 자신만의 도구 추가

```bash
# 예제 복사
cp examples/add_custom_tools.py my_tools.py

# 도구 정의를 위해 편집
# 그런 다음 카탈로그에 통합
```

### 테스트 실행

```bash
pytest tests/ -v
```

### 문서 읽기

- `docs/USAGE_KR.md` - 상세 사용 가이드
- `docs/ARCHITECTURE_KR.md` - 시스템 설계
- `docs/METRICS_KR.md` - 평가 메트릭
- `PROJECT_OVERVIEW_KR.md` - 완전한 개요

## 문제 해결

### "OPENROUTER_API_KEY not set"

```bash
export OPENROUTER_API_KEY="your-key-here"
```

### "Module not found"

```bash
pip install -r requirements.txt
```

### "API Error"

API 키가 유효한지 확인:
```bash
echo $OPENROUTER_API_KEY
```

다른 모델 시도:
```bash
python main.py --model anthropic/claude-3-haiku
```

### 낮은 정확도

이것은 prompt-only 모드에서 예상됩니다. RAG 모드를 시도하세요:
```bash
python main.py --modes rag rag_fewshot
```

## 일반 명령어

```bash
# 전체 벤치마크
python main.py

# 특정 시나리오
python main.py --scenarios insurance

# 특정 모드
python main.py --modes rag rag_fewshot

# 다른 모델
python main.py --model anthropic/claude-3-opus

# 커스텀 출력 디렉토리
python main.py --output my_results/

# 설정 확인
python verify_setup.py

# 테스트 실행
pytest tests/

# 단일 시나리오 예제
python examples/run_single_scenario.py
```

## 비용 추정

실행당 대략적인 비용 (Claude 3.5 Sonnet 사용):

- **단일 시나리오, 단일 모드**: $0.05-0.10
- **단일 시나리오, 모든 모드**: $0.20-0.40
- **모든 시나리오, 모든 모드**: $0.50-1.00

비용은 다음에 따라 달라집니다:
- 모델 선택 (Haiku가 더 저렴, Opus가 더 비쌈)
- 시나리오 길이 (더 많은 턴 = 더 높은 비용)
- 테스트된 모드 수

## 지원

- **문서**: `docs/` 폴더 확인
- **예제**: `examples/` 폴더 확인
- **이슈**: GitHub 이슈 열기
- **질문**: 토론 시작

---

**벤치마크 준비 완료? 지금 `python main.py` 실행!**
