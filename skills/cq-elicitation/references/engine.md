# Axioth 파일과 판정

로컬 axioth-engine 5e314dc의 packages/axioth/src/cq/load.mjs와 packages/core/src/cq/{analyze,verdict,run}.mjs 기준이다. Codex와 Claude Code 모두 SKILL.md가 있는 폴더 전체를 사용한다. 아래 명령은 그 폴더에서 실행한다.

- 출력 루트에 scope.yaml, gap-analysis.md, expert-review.md를 두고 cqs/CQ-01.yaml과 queries/CQ-01.rq를 같은 ID로 연결한다. [질의 틀](../assets/templates/CQ.rq)을 실제 질문에 맞게 바꾼다. 한 쿼리에 모든 PREFIX를 선언하고 로컬 SELECT 또는 ASK를 쓴다. 외부 SERVICE나 업데이트를 넣지 않는다.
- YAML의 sources, assumptions, concepts, relations는 문자열 배열이다. data에는 관측·결측·미확인 범위, model에는 표현 가능한 경로와 없는 관계를 따로 쓴다. 실매핑이면 IRI와 모델 버전, 검증 데이터 버전을 기록한다. defaults는 선택적 변수명→입력값 객체다.
- mapping은 가상 어휘 draft 또는 실제 IRI와 경로를 확인한 mapped이다. syntax는 unchecked/valid/invalid, execution은 not_run/fixture/target/failed, verification은 unverified/passed/failed다. 실제 대상 실행에는 mapped가 필요하다. 입력 변경 시 검증 상태를 초기화한다. 합성 성공만으로 mapped로 올리지 않는다.
- expected는 ASK면 `{boolean: false}`, SELECT면 `{var: result, values: ["A", "B"]}` 같은 집합 비교다. 변수명에서 ?를 뺀다. contains는 부분 집합만 확인한다. 프로젝트 네임스페이스는 비교 시 제거된다. 다열 대응은 키와 값을 충돌 없이 묶거나 별도 행 검사를 둔다. 빈 집합도 명시하고 근거가 없으면 expected를 생략한다. 실행 결과를 복사해 정답으로 삼지 않는다.

Python 3과 PyYAML로 `python3 scripts/build.py OUTPUT --review`을 실행한다. cqs/*.md, questions.json, queries/manifest.json은 덮어쓰므로 기존 수기 수정은 먼저 보존한다. 분석용 [config.json](../examples/music/config.json)은 questions.json 배열과 필수 ontology, 선택 data를 지정한다. 실행용 manifest의 file은 manifest와 같은 폴더 기준이다. draft는 implemented=false라서 기대값 일치에도 엔진의 종합 판정은 todo이다. mapped도 정확성은 별도로 확인한다.

## 재현

Node 24와 의존성이 설치된 엔진 경로가 필요하다. 아래 테스트는 예제 전용이다.

```sh
python3 scripts/build.py examples/music --check
node scripts/test.mjs ../../../axioth-engine
```

새 사례에는 테스트의 경로, 네임스페이스, fixture와 단언을 교체한다. 엔진 loadProject/analyze로 참조 오류를 보고 Oxigraph 메모리 Store에서 loadFiles/runAll로 파싱·실행 및 기대값을 확인한다. 예상한 행과 중복, 값 누락도 검사한다. 데이터 한 조건을 바꿔 기존 기대값이 실패하는지 확인한다. 엔진이 없으면 미실행 상태를 유지한다. CLI 적재본이나 서비스에는 쓰지 않는다.
