# NudgePet-Maker

[English](README.md) | **한국어**

[NudgeLine](https://github.com/rareram/NudgeLine)에서 사용할 나만의 데스크톱 마스코트(`.nudgepet`)를 쉽게 만들고 공유할 수 있는 공식 가이드·스킬·도구 모음입니다.

코딩이나 애니메이션 툴을 다룰 줄 몰라도 괜찮습니다. 반려동물 사진이나 직접 만든 오리지널 캐릭터를 평소 쓰는 AI에게 맡기고, `.nudgepet` 파일 하나로 NudgeLine에 바로 적용할 수 있습니다.

---

## 3단계로 바로 시작하기

### 1단계. 공식 샘플 먼저 체험해 보기
1. [`samples/sapsali_sample.nudgepet`](samples/sapsali_sample.nudgepet) 파일을 내려받습니다(GitHub에서 파일을 연 뒤 **Download raw file** 버튼 클릭).
2. **NudgeLine > 설정 > 외관 > 커스텀 펫 추가**를 열거나, Finder에서 `.nudgepet` 파일을 바로 더블클릭합니다.
3. 편집기에서 모자(산타모자·갓·노란 오리·작은 눈사람), 안경(선글라스·소용돌이 안경), 앞발(국기) 소품의 위치와 각도를 직접 맞춰 본 뒤 **추가**를 누르세요.

### 2단계. AI로 나만의 펫 이미지 만들기
사용 환경에 맞는 경로 하나를 골라 진행하세요.

- **경로 A. 일반 유저 (웹 AI: ChatGPT, Claude, Gemini 등)**
  1. 포즈·동작 참고 이미지 [`samples/sapsali_keyframes_4f.png`](samples/sapsali_keyframes_4f.png) 1장만 내려받습니다(`.nudgepet` 파일은 Base64 텍스트 용량이 커서 채팅창에 직접 올리지 않는 편이 토큰을 크게 아낍니다).
  2. [`prompts/CREATE_PET_PROMPT_KR.md`](prompts/CREATE_PET_PROMPT_KR.md)를 열어 1단계 프롬프트와 종별 완성 예시를 복사합니다.
  3. 반려동물 사진 + 참고 이미지 + 1단계 프롬프트로 기준 1장을 먼저 확정한 뒤, 2단계 프롬프트로 프레임 확장 및 `.nudgepet` 생성을 이어갑니다.
- **경로 B. AI 에이전트 유저 (Claude Code, Antigravity, Codex 등)**
  - [`skills/nudgepet-maker/`](skills/nudgepet-maker/) 폴더를 에이전트의 스킬 폴더에 설치하면 스크립트와 템플릿이 함께 포함되어 별도 저장소 복사 없이 단일 프레임·파츠 분리 합성(`compose_pet.py`)·프리뷰 검수·`.nudgepet` 패키징까지 한 번에 진행할 수 있습니다.

### 3단계. `.nudgepet` 파일로 묶고 NudgeLine에 넣기
이 저장소를 내려받은 뒤(Git을 모르셔도 GitHub 상단 **Code > Download ZIP**으로 내려받아 압축을 풀면 됩니다), 투명 PNG 프레임 폴더(`frame_000.png` ... `frame_015.png`)와 [`templates/pet_config.example.json`](templates/pet_config.example.json)을 참고해 만든 설정 파일을 준비하고 터미널에서 아래 명령어 한 줄만 실행하세요(macOS 기본 `python3`만 사용하며 추가 설치가 필요 없습니다).

```bash
python3 scripts/pack_nudgepet.py \
  --frames ./my_pet_frames \
  --config ./my_pet_config.json \
  --output ./my_pet.nudgepet
```

이미 가지고 있는 `.nudgepet` 파일이 규격에 맞는지 미리 검사할 수도 있습니다.

```bash
python3 scripts/pack_nudgepet.py --verify ./my_pet.nudgepet
```

완성된 `my_pet.nudgepet` 파일을 더블클릭하거나 NudgeLine 커스텀 펫 편집기에 끌어다 놓으세요. 편집기에서 소품 위치·각도 조절, 먹이 이모지, 말풍선 의성어, 숨김 오프셋을 손본 뒤 **`.nudgepet` 내보내기**를 누르면 친구에게 바로 공유할 수 있는 파일이 저장됩니다.

---

## 폴더 구성 안내

| 경로 | 설명 |
| --- | --- |
| [`README.md`](README.md) / [`README_KR.md`](README_KR.md) | 3단계 사용자 가이드 (영문 / 한글) |
| [`FORMAT.md`](FORMAT.md) / [`FORMAT_KR.md`](FORMAT_KR.md) | `.nudgepet` v1 전체 포맷 규격, 캔버스 비율, 5단계 보안 검증 규칙 |
| [`skills/nudgepet-maker/SKILL.md`](skills/nudgepet-maker/SKILL.md) | AI 에이전트용 재사용 스킬 (제작 워크플로우 + 저작권 안내 포함) |
| [`prompts/CREATE_PET_PROMPT_EN.md`](prompts/CREATE_PET_PROMPT_EN.md) | 일반 사용자용 복붙 프롬프트 (영문) |
| [`prompts/CREATE_PET_PROMPT_KR.md`](prompts/CREATE_PET_PROMPT_KR.md) | 일반 사용자용 복붙 프롬프트 (한글) |
| [`scripts/pack_nudgepet.py`](scripts/pack_nudgepet.py) | 외부 설치 없는 Python 3 `.nudgepet` 패키저 및 검증기 |
| [`scripts/compose_pet.py`](scripts/compose_pet.py) | 레이어 기반 2D 파츠 합성기 (개별 파츠 폴더·3x2 시트 -> 프레임 + `headTrack4x` 자동 생성) |
| [`templates/pet_config.example.json`](templates/pet_config.example.json) | 바로 수정해 쓰는 메타데이터 템플릿 |
| [`templates/rig.example.json`](templates/rig.example.json) | 파츠 조립 좌표·피벗·모션 프리셋 설정 템플릿 |
| [`samples/sapsali_sample.nudgepet`](samples/sapsali_sample.nudgepet) | NudgeLine 공식 오리지널 삽살이 샘플 파일 (16프레임 풀버전) |
| [`samples/sapsali_lite_4f.nudgepet`](samples/sapsali_lite_4f.nudgepet) | NudgeLine 빠른 체험 및 포맷 구조 확인용 4프레임 경량 샘플 |
| [`samples/sapsali_keyframes_4f.png`](samples/sapsali_keyframes_4f.png) | 웹 AI 첨부용 4키프레임 포즈·동작 범위 참고 이미지 (`640x232`) |

---

## 예쁘게 만드는 실전 팁

- **바를 잡는 앞발은 고정하세요**: 펫은 화면 왼쪽 모서리를 위쪽 앞발(`위에서 26.7%` 높이)로 붙잡고 매달립니다. 이 앞발 위치가 흔들리지 않아야 마우스를 피해 숨을 때 자연스럽게 회전합니다.
- **1장으로 먼저 테스트하세요**: 애니메이션 없이 투명 PNG `1장`만 넣어도 바로 동작합니다. 화면 모서리에 걸린 비율이 마음에 들면 `8~16장`으로 움직임을 늘려 보세요.
- **소품 좌표와 각도는 JSON에서 외울 필요 없습니다**: 기본값 `0`으로 묶어 NudgeLine에 불러온 뒤, 편집기 미리보기에서 모자·안경·앞발 3슬롯 소품의 위치(X/Y)와 각도(Angle, 정면 펫의 기울기 보정 포함)를 직접 맞추고 다시 내보내면 가장 정확합니다.
- **소품이 필요 없는 자유형 캐릭터·사물도 가능합니다**: 본인 아바타나 좋아하는 사물처럼 모자·안경·국기 연동이 필요 없다면 `accessories.enabled`를 `false`로 두고 자유로운 포즈로 제작할 수 있습니다.
- **Apple 단축어로 상황별 동작 바꾸기**: 같은 캐릭터로 여러 상태(집중·휴식·야간 등)의 `.nudgepet` 파일을 따로 만들어 두고 Apple 단축어와 연동하면 시간대나 집중 모드에 따라 자동으로 다른 표정·동작을 띄울 수 있습니다.

---

## 안심하고 만들고 공유하기 위한 저작권 안내

NudgePet-Maker와 NudgeLine은 **내 반려동물과 직접 만든 오리지널 캐릭터**를 즐겁게 꾸미고 나누기 위한 도구입니다.

- 내 반려동물 사진, 본인 아바타, 직접 만든 캐릭터·사물처럼 저작권과 초상권 사용 권한이 분명한 이미지로 제작하면 친구와 파일을 나누거나 화면을 공유할 때도 걱정이 없습니다.
- 다른 사람의 저작권·상표권·초상권이 걸린 소재나 불법·유해한 콘텐츠는 피하고, 비슷한 분위기의 나만의 오리지널 디자인으로 새롭게 만들어 보세요.
- 직접 만들고 공유하는 `.nudgepet` 파일의 권리 확인과 책임은 제작·배포하는 사용자 본인에게 있습니다.

---

## 라이선스

- **코드·스킬·프롬프트·템플릿·문서**: [MIT License](LICENSE) (`Copyright (c) 2026 rareram`)
- **사용자 제작 결과물**: 이 도구로 직접 만든 `.nudgepet` 파일의 권리는 전적으로 제작한 사용자 본인에게 있으며, MIT 라이선스의 제한을 받지 않습니다.
- **공식 샘플 아트웍 (`samples/`)**: NudgeLine 체험 및 포즈 참고용으로 제공되며, 무단 상업 재배포 예외 사항은 [`samples/NOTICE.md`](samples/NOTICE.md)를 참고해 주세요.
