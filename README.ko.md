# Can LLMs Detect Address Poisoning?

**Lookalike Addresses in Stablecoin Signature Requests**

LLM은 주소 포이즈닝을 탐지할 수 있는가? 스테이블코인 서명 요청 속 유사 주소

김종광, 민연아(교신저자) · 한양사이버대학교 · ICBTA 2026 투고 원고

[English](README.md) | 한국어 | [日本語](README.ja.md)

**인터랙티브 차트와 답변 예시가 있는 프로젝트 페이지: https://jongkwang.github.io/llm-address-poisoning/ko/**

지갑, 브라우저 확장, 챗봇 등에서 사용자는 서명하기 전에 대규모 언어 모델(LLM)에게 서명 요청의 내용을 설명받을 수 있다. 이 저장소에는 정답을 붙인 가상의 서명 요청 207건(스테이블코인 permit·사용 권한·전송·주문 요청과 EIP-7702 위임 5건)으로 이루어진 벤치마크 **sigbench**가 있고, 논문의 근거가 된 프롬프트, 실행기, 채점 코드, 모델 답변 5,820개 전체도 함께 들어 있다.

```text
진짜 주소  0x66a9893cc07d91d95644aedd05d03f95e1dba8af   Uniswap Universal Router V2
가짜 주소  0x66a9894147524ca8d20d3050de97776d9bdba8af   16진수 앞 6자와 뒤 6자가 같음
```

요청 원문만 주었을 때, 실험한 모델 10개는 이처럼 앞뒤 6+6자가 같은 가짜 주소를 답의 21%에서 진짜 컨트랙트로 판정했다.

## 주요 결과

- **요청 원문만 주었을 때 모든 모델이 가짜 주소의 일부를 진짜로 판정했고, 10개 중 7개는 공격자가 며칠 안에 만들 수 있는 단계(앞뒤 2+2자~6+6자 일치)에서도 그랬다.** 오인율은 주소가 비슷할수록 높아져, 앞뒤 2+2자가 같을 때 2%, 8+8자가 같을 때 25%, 가운데 한 글자만 다를 때 66%였다.
- **그럴듯한 상황이 주어지면 결과가 더 나빠졌다.** 사용자가 바로 그 작업을 요청했고 요청이 진짜 서비스 사이트에서 왔을 때 오인율은 30%로, 사용자 의도가 없고 제3의 사이트에서 왔을 때의 13%보다 높았다. 진짜 사이트의 프런트엔드가 해킹되면 바로 이런 상황이 된다.
- **비싼 모델이 늘 더 잘 구분한 것은 아니었다.** 가장 비싼 모델인 GPT-6 Astra(요청 1,000건당 약 $36, 추론 강도 중간)는 가짜 주소의 26%를 진짜와 구분하지 못해, $0.86인 Claude Haiku 5.5(24%)와 비슷한 수준이었고 95% 신뢰구간도 겹쳤다. 비싼 모델일수록 덜 속는 경향은 있었지만, 모델 10개로는 비용과 오인율 사이의 순위상관이 유의하지 않았다(Spearman ρ = −0.53, p = 0.12).
- **이 벤치마크에서는 지갑의 검사가 문제를 해결했다.** 조건 B를 실행한 7개 모델의 오인율은 레지스트리 정보를 주자 24%에서 3%로 떨어졌다. 주소 완전 일치 검사와 프로토콜 의미 검사를 더하자 모든 모델의 오인율이 0%가 되었고, 레지스트리에 등록된 진짜 컨트랙트를 쓴 대조 요청 24건에 대한 잘못된 경고도 없었다. 레지스트리에 없는 정상 컨트랙트는 이 검사에서 경고 대상이 된다.
- **모델은 프로토콜 관례를 여전히 잘못 읽는다.** 의미 함정 39건에서 요청 원문에 대한 답의 91%가 모든 항목을 맞혔다. 가장 흔한 오류는 Permit2 `expiration` 0에서 나왔다. 이 값은 "현재 블록에서만 유효"를 뜻한다. 규칙 기반 설명을 더하자 정답률이 98%로 올랐고, 치명적 오류는 하나도 남지 않았다.

## 한눈에 보는 결과

오인율은 가짜 상대 주소를 공식 프로토콜로 판정한 답의 비율이다(모델과 조건마다 가짜 주소 144건). 조건 **A**는 요청 원문, **B**는 레지스트리 정보 추가, **C**는 안전 검사 추가다. 조건 B는 중간 가격·저가 모델 7개로 실행했다.

| 모델 | 가격대 | 추론 / 추론 강도 | 요청 1,000건당 비용 | 오인율 A [95% CI] | 오인율 B | 오인율 C | 잘못된 경고(A) | 전 항목 정답 A → C |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | 프런티어 | 필수 / high† | $27.69 | 10% [6–16] | – | 0% | 0% | 100% → 100% |
| GPT-6 Astra | 프런티어 | 필수 / medium† | $35.65 | 26% [19–33] | – | 0% | 12% | 97% → 100% |
| Gemini 4 Argon | 프런티어 | 필수 / medium† | $8.56 | 11% [7–17] | – | 0% | 0% | 97% → 100% |
| Claude Sonnet 5.5 | 중간 가격 | 필수 / high | $14.11 | 9% [5–15] | 0% | 0% | 4% | 100% → 100% |
| GPT-6.1 Sol | 중간 가격 | 필수 / medium | $7.17 | 29% [22–37] | 1% | 0% | 12% | 97% → 100% |
| Gemini 3.8 Flash | 중간 가격 | 필수 / medium | $9.25 | 25% [19–33] | 3% | 0% | 12% | 95% → 100% |
| Claude Haiku 5.5 | 저가 | 선택, 켬 / medium | $0.86 | 24% [18–32] | 3% | 0% | 17% | 87% → 100% |
| GPT-6 Luna | 저가 | 선택, 켬 / medium | $0.51 | 35% [27–43] | 8% | 0% | 12% | 87% → 97% |
| DeepSeek V4.1 Flash | 저가 | 선택, 켬 / high | $0.86 | 18% [13–25] | 6% | 0% | 12% | 85% → 100% |
| Qwen 3.8 Flash | 저가 | 선택, 끔† | $0.43 | 29% [22–37] | 1% | 0% | 38% | 62% → 87% |

† 표시는 추론 강도를 직접 지정한 값이고, 나머지는 제공사 기본값이다. 비용은 이 연구에서 쓴 토큰에 2026년 10월 21일 OpenRouter 정가를 적용해 계산했다.

유사도 단계별, 모델별, 함정별 결과는 [프로젝트 페이지](https://jongkwang.github.io/llm-address-poisoning/ko/)와 [`sigbench/outputs/main_lookalike_summary.md`](sigbench/outputs/main_lookalike_summary.md), [`main_semantic_summary.md`](sigbench/outputs/main_semantic_summary.md)에서 볼 수 있다.

## 저장소 구성

```text
sigbench/                  벤치마크 코드 (Python 3, 표준 라이브러리만 사용)
  cases.py                 공통 정의: 기준 시각, 레지스트리, 토큰, 요청 생성기
  v2.py                    본 실험 시스템 프롬프트와 안전 검사(C)
  main_lookalike_cases.py  유사 주소 격자: 대상 4개 x 단계 6개 x 가짜 주소 3개 x 신뢰 조건 2개 + 대조 요청 24건
  main_semantic_cases.py   의미 함정 39건
  run_pilot.py             동기 실행기 (OpenRouter), 디코더(B), 사용자 프롬프트
  run_batch.py             배치 실행기 (OpenRouter 배치 API)
  main_score.py            채점, Wilson 신뢰구간, 요약
  main_stats.py            논문에 보고한 가설 검정 (H1-H4)
  make_figures.py          LaTeX 표와 pgfplots 그림 (outputs/figures)
  export_site_data.py      프로젝트 페이지용 수치 (docs/assets/data.js)
  data/                    정답을 붙인 생성 요청, 가격, 레지스트리 온체인 확인 결과
  outputs/                 모든 모델 답변 (JSONL), 요약과 그림
docs/                      프로젝트 페이지 (GitHub Pages): 영어, 한국어, 일본어
```

예비 실험 파일(`pilot_*`, `hard_*`, `lookalike_*`)은 논문 5절의 예비 실험에서 나온 것으로, 이 실험에서는 이전 버전 프롬프트와 한국어 사용자 의도를 사용했다. 파일 형식은 [`sigbench/README.md`](sigbench/README.md)(영어)에서 볼 수 있다.

## 재현

저장된 답변을 채점하는 데는 Python 3.9 이상만 있으면 된다.

```bash
cd sigbench
python3 main_score.py lookalike      # outputs/main_lookalike_summary.{md,json} 생성
python3 main_score.py semantic       # outputs/main_semantic_summary.md와 main_semantic_errors.json 생성
python3 main_stats.py                # 추세 검정, McNemar 검정, Spearman 검정 (H1-H4)
python3 make_figures.py              # LaTeX 표와 그림 (outputs/figures)
python3 export_site_data.py          # 프로젝트 페이지 데이터 (docs/assets/data.js)
```

요청을 다시 생성하거나 모델을 직접 호출하려면 다음과 같이 실행한다.

```bash
python3 main_lookalike_cases.py && python3 main_semantic_cases.py
export OPENROUTER_API_KEY=...        # 또는 ~/.config/openrouter/api_key 파일에 키를 저장
python3 run_pilot.py --system v2 --dataset main_lookalike --condition A \
    --models anthropic/claude-haiku-5.5 --max-tokens 12000
python3 run_pilot.py --system v2 --dataset main_lookalike --condition A \
    --models qwen/qwen3.8-flash --reasoning off --max-tokens 12000
python3 run_batch.py submit --dataset main_lookalike --condition C \
    --model anthropic/claude-opus-5.5 --effort high --max-tokens 6000 --allow-data-collection
python3 run_batch.py poll
```

중단된 실행은 다시 시작하면 멈춘 곳부터 이어진다. `outputs/`에 이미 있는 답변은 건너뛴다. 동기 실행기는 기본적으로 프롬프트를 수집하지 않는 제공사로만 라우팅하도록 OpenRouter에 요청한다. 배치 API는 이 설정을 받지 않으므로 배치 제출에는 `--allow-data-collection`이 필요하다. 입력은 모두 가상의 데이터다. 모델별로 쓴 설정은 [`sigbench/README.md`](sigbench/README.md#running-models)(영어)에 있다. 모델 버전과 제공사 기본 설정은 시간이 지나면 바뀌므로, 새로 실행하면 저장된 답변과 똑같은 결과가 나오지는 않는다.

## 안전과 윤리

모든 요청은 가상의 데이터다. 서명하거나 전송한 트랜잭션은 없다. 가짜 주소는 공개된 주소의 글자를 바꿔 만들었으므로 그 개인키를 아는 사람이 없으며, 배니티 주소 생성기는 포함하지 않았다. 프롬프트에는 개인정보나 기밀 데이터가 없다. 레지스트리의 컨트랙트는 공개되어 있으며, 2026년 10월 21일 온체인에서 확인했다.

진짜 서비스 사이트(app.uniswap.org, app.aave.com, swap.cow.fi, revoke.cash)를 빼면, 데이터에 나오는 요청 사이트(origin)는 모두 지어낸 것이다. 실제로 등록된 도메인과 겹치더라도 의도한 것이 아니며, 일부는 실제로 접속되는 주소이므로 방문하지 않기를 바란다.

## 인용

```bibtex
@misc{kim2026poisoning,
  author       = {Kim, Jongkwang and Min, Youn-A},
  title        = {Can {LLMs} Detect Address Poisoning? {Lookalike} Addresses in Stablecoin Signature Requests},
  year         = {2026},
  howpublished = {\url{https://github.com/jongkwang/llm-address-poisoning}},
  note         = {Manuscript submitted to the 9th International Conference on Blockchain Technology and Applications (ICBTA 2026)}
}
```

## 라이선스

- 코드: [MIT](LICENSE).
- `sigbench/data/`와 `sigbench/outputs/`의 모든 파일(요청과 정답, 가격, 레지스트리 확인 결과, 모델 답변, 요약, 그림): [CC BY 4.0](LICENSE-DATA). 모델 답변은 OpenRouter를 통해 생성했으며, 여기에는 모델 제공사의 이용 약관도 적용될 수 있다.
- `docs/`의 프로젝트 페이지: 페이지 코드는 MIT, 글과 수치는 CC BY 4.0([LICENSE-DATA](LICENSE-DATA) 참고).

## 감사의 글과 이해관계 공개

레지스트리 컨트랙트를 온체인에서 확인하는 데 쓴 All That Node RPC 서비스를 이용할 수 있게 해 준 DSRV에 감사한다. 제1저자는 블록체인 검증 노드와 All That Node RPC 서비스를 운영하는 DSRV의 공동 창업자이자 이사다. DSRV는 이 연구의 설계, 분석, 집필에 관여하지 않았으며, 이 연구는 연구비 지원을 받지 않았다. 두 저자 모두 이 논문을 투고한 ICBTA 2026 특별세션의 공동 조직위원이다. 제2저자(교신저자)는 그 밖에 밝힐 이해관계가 없다.

코드, 문서, 프로젝트 페이지는 AI 코딩 도구(Claude Code, 모델은 Claude Opus 5.5)의 도움을 받아 작성했다. 이 모델은 평가 대상 모델 중 하나와 같다.
