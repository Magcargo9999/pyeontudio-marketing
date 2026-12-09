# 판 찾기 결과 (몰아 찍기)

자동 생성: `python3 core/capture/seed_bank.py out/seedbank/*.jsonl`. 카드 고르는 기준은 `pick-rules.md`. 화면 없이 돌린 결과라 캡처하면 같은 판이 나온다(난수·시계 고정).
장면 이름 `f_<캐릭터>_<마왕>_<난수>_<레벨>`을 그대로 `capture.py`에 넣으면 찍힌다. 프레임은 30fps 기준 마왕방 입장부터.

## 원숭이 마왕(지하 1층) — 80판 중 7승

| 캐릭터 | 판 | 승 | 이긴 판 (걸린 시간 · 남은 체력 · 조합) | 진 판 마왕 최저 체력 |
|---|---|---|---|---|
| 늑대 | 8 | 1 | `f_wolf_monkey_4_30` 136초 · 112/195 · rush+tstorm+glacier | 23% 64% 6% 80% 70% 62% 22% |
| 달팽이 | 8 | 1 | `f_snail_monkey_3_30` 88초 · 2/215 · deadeye+forge | 72% 61% 54% 68% 36% 64% 78% |
| 궁수 | 8 | 1 | `f_archer_monkey_3_30` 96초 · 16/107 · deadeye+bstorm+mark | 20% 58% 65% 63% 57% 83% 74% |
| 키메라 | 8 | 0 | - | 68% 15% 71% 34% 59% 54% 54% 59% |
| 리자드 | 8 | 1 | `f_lizard_monkey_7_30` 83초 · 106/202 · deadeye+forge | 70% 23% 34% 12% 2% 7% 63% |
| 악마 총잡이 | 8 | 0 | - | 37% 50% 78% 78% 83% 57% 57% 68% |
| 문어 | 8 | 0 | - | 28% 64% 42% 13% 32% 72% 55% 26% |
| 구슬 유령 | 8 | 1 | `f_ghost_monkey_1_30` 59초 · 40/175 · forge+deadeye | 18% 1% 51% 22% 68% 45% 54% |
| 사슬 악마 | 8 | 1 | `f_twins_monkey_3_30` 61초 · 57/173 · bstorm+forge | 12% 24% 33% 8% 67% 21% 56% |
| 물고기 | 8 | 1 | `f_fish_monkey_8_30` 78초 · 54/190 · forge+tstorm+bstorm | 74% 56% 4% 26% 29% 61% 60% |

## 심연의 마안군주(지하 2층) — 40판 중 13승

| 캐릭터 | 판 | 승 | 이긴 판 (걸린 시간 · 남은 체력 · 조합) | 진 판 마왕 최저 체력 |
|---|---|---|---|---|
| 늑대 | 4 | 1 | `f_wolf_eye_3_30` 101초 · 34/195 · deadeye+frenzy+bstorm | 64% 72% 56% |
| 달팽이 | 4 | 0 | - | 33% 32% 6% 25% |
| 궁수 | 4 | 0 | - | 66% 36% 33% 5% |
| 키메라 | 4 | 0 | - | 58% 25% 56% 20% |
| 리자드 | 4 | 3 | `f_lizard_eye_1_30` 105초 · 126/202 · forge+bstorm<br>`f_lizard_eye_2_30` 110초 · 93/218 · bstorm+forge<br>`f_lizard_eye_4_30` 130초 · 114/202 · tstorm+rush+forge | 17% |
| 악마 총잡이 | 4 | 1 | `f_gun_eye_2_30` 77초 · 9/182 · bstorm+forge | 31% 61% 13% |
| 문어 | 4 | 0 | - | 18% 51% 27% 4% |
| 구슬 유령 | 4 | 3 | `f_ghost_eye_1_30` 77초 · 56/175 · forge+deadeye<br>`f_ghost_eye_2_30` 68초 · 22/175 · bstorm+forge+deadeye<br>`f_ghost_eye_3_30` 75초 · 22/175 · bstorm+tstorm+forge | 12% |
| 사슬 악마 | 4 | 4 | `f_twins_eye_1_30` 75초 · 70/173 · shock+deadeye<br>`f_twins_eye_2_30` 94초 · 84/173 · bstorm+blastwave+forge<br>`f_twins_eye_3_30` 119초 · 64/173 · bstorm+forge<br>`f_twins_eye_4_30` 71초 · 70/173 · bstorm+forge | - |
| 물고기 | 4 | 1 | `f_fish_eye_1_30` 85초 · 26/190 · forge+bstorm | 41% 6% 19% |

