# CLDPilot0002: HD2Cops

향단이와 함께 초차원 Bar에 숨어든 프로그래밍 불량을 잡는 브라우저 사격 게임.

실행: https://hyangdan2.github.io/CLDPilot0002/

## 조작

| 동작 | 휴대폰 (드래그) | PC (마우스) |
| --- | --- | --- |
| 사격 | 손가락을 끌어 조준점을 적에 맞춘다 | 적을 클릭한다. 누르고 있으면 계속 쏜다 |
| 숨기 | 손을 뗀다 | 버튼을 뗀다 |
| 재장전 | 안 쏘면 자동 (손을 떼면 0.5초, 댄 채로 적을 안 겨누면 1초쯤). 바로 하려면 탄창 버튼 | 안 쏘면 자동. 바로 하려면 `R` 또는 탄창 버튼 |
| 레이저 | 게이지가 차면 적을 겨눈 채 왼쪽 위 번개 버튼 | 게이지가 차면 `E` 또는 번개 버튼 |

재장전 중에 쏘면 취소된다. 탄창이 비었으면 취소되지 않는다.

PC 키: `R` 재장전, `E` 레이저, `Esc` 설정. 1분을 버티면 보스가 나오고, 약점이 열렸을 때만 피해를 준다.

## 폴더

- `index.html`: 배포되는 게임. 그림과 엔진이 한 파일에 들어 있다. 직접 고치지 않는다.
- `src/`: 화면과 규칙(`page.html`), 묶는 스크립트. 캐릭터와 원화는 캐릭터 스튜디오 PKPilot0023에 있어서 묶기는 그쪽 작업 폴더에서 한다.
- `bgm.mp3`: 배경 음악. 구글 Lyria로 만든 곡에서 48마디(95 BPM, 121초)를 잘라 끊김 없이 반복한다. `src/loop.py`가 자른다
- `sfx.mp3`: 효과음 30개를 한 파일에 담았다. `src/sfx.py`가 만든다
- `tests/`: Playwright 검사. `python tests/test_game.py`, `test_talk.py`, `test_mouse.py`, `test_music.py`, `test_reload.py`
- `tests/mem.swift`: 아이폰과 같은 WebKit에서 장면별 메모리와 프레임을 잰다 (macOS). `swiftc -O tests/mem.swift -o /tmp/mem && /tmp/mem index.html`. 최대 700MB를 넘기지 않는다. `will-change`를 다시 넣으면 아이폰에서 페이지가 닫힌다.

`main`에 올리면 GitHub Pages에 바로 공개된다. 올리기 전에 승인을 받는다.

## 남은 일

- 실제 휴대폰 확인과 소리 확인
- 난이도 조절 (플레이 의견 반영)
- PC 가로 화면의 옆 조준에서 총과 머리 분리

향단이 목소리는 `voice.mp3` 한 파일이다 (Gemini 3.8 Flash TTS, 목소리 Kira). `src/voice.py`가 녹음한 대사 15줄을 묶는다. 대사를 바꾸면 그 줄을 다시 녹음해야 한다. 설정에서 끌 수 있다.
