/* ═══ 사랑 체인 16종 — 첫사랑 → 연애 → 결혼 → 위기 → 해로/이혼/재회 ═══
   need(s)는 엔진이 판정. set 은 love 상태에 병합. scene 은 보통 'love' (위기는 'fall' 변형)
   v18: 나이 점프(30대 +3·40대 +4)가 창을 건너뛰어 결혼 체인이 끊기던 문제 — 창을 넓히고 엔진(nextSpecialAge)이
   조건을 채운 사랑 이벤트 앞에서 멈춘다. lv4 결혼 25~45 · lv6 위기 38~50 · lv7a/b/c 40~56 · lv5b 31~45 */
window.LIFE_LOVE = [

{ id: 'lv1', amin: 15, amax: 17, scene: 'love', stamp: '첫사랑', title: '첫사랑 씨앗', bm: 'love17', need: function (s) { return !s.love.path; },
  text: '교실 창가 자리, 벚꽃잎이 문제집 위에 내려앉는다. 그 애가 옆자리에 앉아 "이 문제 같이 풀래?"라고 묻는다. 가슴이 한 번 크게 뛰었다.',
  choices: [
    { t: '용기를 내어 고백한다', eff: { charm: 4, happy: 5 }, tip: '고백', res: '말이 끝나기도 전에 그 애가 웃었다. "나도." 벚꽃이 그날 처음으로 눈에 들어왔다.', set: { path: 'confess' } },
    { t: '망설이다 그냥 친구로 남는다', eff: { iq: 2, happy: -2 }, tip: '망설임', res: '문제집만 끝까지 풀었다. 그 애는 종이접기 배를 접어 책갈피에 꽂아 주었다. 잊지 못할 봄이다.', set: { path: 'miss' } },
    { t: '지금은 공부가 먼저라고 마음을 접는다', eff: { iq: 5, happy: -3 }, tip: '공부', res: '연필을 더 세게 쥐었다. 그 애의 웃음소리는 교실 문을 닫고 나서야 사라졌다.', set: { path: 'study' } }
  ] },

{ id: 'lv2a', amin: 17, amax: 24, scene: 'love', stamp: '연인', title: '벚꽃길의 연인', need: function (s) { return s.love.path === 'confess' && !s.love.stage; },
  text: '손을 잡고 걷는 벚꽃길, 바람이 꽃잎을 흩뿌린다. 그 애가 "우리, 오래 갈 수 있을까?"라고 조용히 묻는다.',
  choices: [
    { t: '같이 도서관에서 공부하며 함께 간다', eff: { iq: 3, happy: 4 }, tip: '함께', res: '서로의 문제집을 바꿔 들고 풀었다. 함께 공부하니 성적이 더 빨리 올랐다.', set: { stage: 'dating', partner: 1 } },
    { t: '사소한 오해로 다툰다', eff: { happy: -3, iq: 2 }, tip: '다툼', res: '한 주 동안 말이 없었다. 결국 먼저 사과했고, 그 뒤로 서로를 아꼈다.', set: { stage: 'dating', partner: 1 } }
  ] },

{ id: 'lv2b', amin: 19, amax: 26, scene: 'love', stamp: '놓친 첫사랑', title: '놓친 봄', need: function (s) { return (s.love.path === 'miss' || s.love.path === 'study') && !s.love.stage && !s.flags.lv2b; },
  text: '오래된 친구와 저녁 모임. 지난 소식이 오가다 그 이름이 나온다. "걔 결혼한다던데?" 손에 든 컵을 내려놓지 못했다.',
  choices: [
    { t: '그 애의 연락처를 조용히 저장해 둔다', eff: { happy: 2, charm: 1 }, tip: '여운', res: '저장된 번호를 수십 번 열어 봤다. 결국 전화는 걸지 못했다.', set: {}, flag: 'lv2b' },
    { t: '잊기로 하고 그날 밤 길게 걷는다', eff: { happy: -1, body: -1 }, tip: '잊기', res: '새벽의 거리가 조용했다. 다음 날 아침, 조금 더 단단해진 자기 자신을 발견했다.', set: {}, flag: 'lv2b' }
  ] },

{ id: 'lv3', amin: 24, amax: 32, scene: 'love', stamp: '청혼', title: '청혼의 밤', need: function (s) { return s.love.path === 'confess' && s.love.stage === 'dating' && !s.flags.lv3; },
  text: '한강이 보이는 식당, 반지 상자는 아직 주머니 속에서 묵직하다. 그 애가 "오늘 무슨 날이야?"라고 웃는다.',
  choices: [
    { t: '주머니에서 반지 상자를 꺼낸다', eff: { happy: 6, charm: 3 }, tip: '청혼', res: '"응, 하자." 식당 사람들이 박수를 쳤다. 한강의 불빛이 유난히 밝았다.', set: { engaged: 1 }, flag: 'lv3' },
    { t: '아직은 이르다며 이야기를 돌린다', eff: { iq: 2, happy: -2 }, tip: '이별', res: '그 애는 웃으며 고개를 끄덕였다. 몇 달 뒤, 두 사람은 서로 다른 길을 갔다.', set: { stage: 'broken' }, flag: 'lv3' },
    { t: '지금은 각자 커리어에 집중하자고 말한다', eff: { iq: 3, happy: -1 }, tip: '이별', res: '두 사람은 마지막으로 안았다. 그 뒤로 각자의 밤이 길어졌다.', set: { stage: 'broken' }, flag: 'lv3' }
  ] },

{ id: 'lv3b', amin: 30, amax: 39, scene: 'love', stamp: '재회', title: '우연한 재회', need: function (s) { return (s.love.path === 'miss' || s.love.path === 'study') && !s.love.stage && !s.flags.lv3b; },
  text: '주말 오후 서점 앞. 익숙한 뒷모습이 돌아선다. 그 애는 잠깐 눈을 크게 떴다가 웃는다. "오랜만이야."',
  choices: [
    { t: '연락처를 교환하고 다음 약속을 잡는다', eff: { charm: 3, happy: 4 }, tip: '재회', res: '카페에서 두 시간이 후딱 갔다. 그날 밤, 휴대폰에 메시지가 한 줄 왔다.', set: { stage: 'dating', partner: 2, reunion: 1, engaged: 1 }, flag: 'lv3b' },
    { t: '반갑게 인사만 하고 지나친다', eff: { iq: 2, happy: -1 }, tip: '스치는 인연', res: '서점 문을 나서며 한 번 뒤돌아봤다. 그 애는 이미 다른 책을 고르고 있었다.', set: {}, flag: 'lv3b' }
  ] },

{ id: 'lv4', amin: 25, amax: 45, scene: 'love', stamp: '결혼', title: '작은 결혼식', need: function (s) { return s.love.engaged && s.love.stage !== 'married'; },
  text: '예식장 입구에 하얀 꽃이 놓였다. 신부·신랑의 손이 떨린다. 사회자가 이름을 부르고, 두 사람이 마주 본다.',
  choices: [
    { t: '가족과 가까운 사람만 불러 조촐하게 연다', eff: { happy: 6, charm: 2 }, tip: '결혼', res: '스무 명 남짓한 식이었다. 축가도 없었지만 박수가 길었다. 두 사람은 이제 한 가족이다.', set: { stage: 'married', spouse: 1 }, flag: 'lv4' },
    { t: '양가 부모님을 설득해 큰 잔치를 연다', eff: { happy: 4, money: -400, charm: 3 }, tip: '결혼', res: '예식장 계단에 사람들이 가득했다. 하객 명단이 꽤 길었다.', set: { stage: 'married', spouse: 1 }, flag: 'lv4' },
    { t: '아직은 결혼보다 각자의 길을 택한다', eff: { iq: 3, happy: -2 }, tip: '보류', res: '두 사람은 서로를 보내기로 했다. 결혼식장 예약은 취소됐다.', set: { stage: 'broken', engaged: 0 }, flag: 'lv4' }
  ] },

{ id: 'lv5', amin: 27, amax: 40, scene: 'love', stamp: '새 인연', title: '이별의 상처', need: function (s) { return (s.love.stage === 'broken' || (s.startAge >= 30 && !s.love.stage)) && !s.flags.lv5 && !s.love.engaged; },
  text: '이별의 여운이 오래 남았다. 주말 아침, 친구가 "오늘 소개할 사람 있어"라고 말한다.',
  choices: [
    { t: '용기를 내어 소개팅에 나간다', eff: { charm: 3, happy: 4 }, tip: '새 인연', res: '카페 창가 자리. 처음엔 어색했지만 웃을 때 눈이 예뻤다. 두 사람은 그날 저녁을 함께 먹었다.', set: { stage: 'dating2', partner: 3 }, flag: 'lv5' },
    { t: '혼자가 편하다며 거절한다', eff: { iq: 2, happy: 1 }, tip: '혼자', res: '주말 아침을 온전히 내 것으로 썼다. 나쁘지 않았다.', set: { stage: 'alone' }, flag: 'lv5' }
  ] },

{ id: 'lv5b', amin: 31, amax: 45, scene: 'love', stamp: '결혼', title: '늦은 결혼', need: function (s) { return s.love.stage === 'dating2' && !s.flags.lv4; },
  text: '두 번째 인연과의 시간이 쌓였다. 어느 날 저녁, 그 사람이 "우리, 그냥 살아볼래요?"라고 웃으며 말한다.',
  choices: [
    { t: '가볍게 동거부터 시작한다', eff: { happy: 5, charm: 2 }, tip: '동거', res: '작은 아파트에 두 사람의 컵이 놓였다. 아침 모닝커피가 생겼다.', set: { stage: 'married', spouse: 2 }, flag: 'lv4' },
    { t: '혼인신고를 하고 정식으로 가정을 이룬다', eff: { happy: 5, money: -200, charm: 2 }, tip: '결혼', res: '구청 창구에서 도장을 찍었다. 종이 한 장이 무겁고 따뜻했다.', set: { stage: 'married', spouse: 2 }, flag: 'lv4' }
  ] },

{ id: 'lv6', amin: 38, amax: 50, scene: 'fall', stamp: '위기', title: '부부의 위기', bm: 'divorce38', need: function (s) { return s.love.stage === 'married' && !s.flags.lv6; },
  text: '열흘째 서로 눈도 마주치지 않았다. 현관문 앞에서 {he} 멈춰 서서 조심스럽게 말했다. "우리… 이대로 끝낼 거야, 아니면 한 번만 더 얘기해 볼까?"',
  choices: [
    { t: '한 번 더 노력한다 — 상담 예약을 잡고 재약속한다', eff: { happy: 3, charm: 2 }, tip: '노력', res: '부부 상담 예약 문자를 보냈다. 열흘 만에 식탁에 두 그릇이 나란히 놓였다.', set: { crisis: 'effort' }, flag: 'lv6' },
    { t: '각자의 길을 간다 — 이혼을 선택한다', eff: { happy: -2, money: -300 }, tip: '이혼', res: '서류에 서명하는 손이 떨렸다. 문 밖에서 마지막으로 서로를 봤다. 원망은 없었다.', set: { crisis: 'divorce', stage: 'divorced' }, flag: 'lv6' },
    { t: '냉전으로 버틴다', eff: { happy: -4, body: -1 }, tip: '냉전', res: '같은 집, 다른 방. 그 뒤로는 식탁에서 말을 주고받지 않았다.', set: { crisis: 'cold' }, flag: 'lv6' }
  ] },

{ id: 'lv7a', amin: 40, amax: 55, scene: 'love', stamp: '해로', title: '다시 식탁에 마주 앉아', need: function (s) { return s.love.crisis === 'effort' && !s.love.crisisDone; },
  text: '상담실을 나와 처음으로 둘이서 저녁을 먹었다. 그 사람이 조심스럽게 천천히 말을 꺼낸다. "그날… 네가 힘들었던 거, 나는 몰랐어."',
  choices: [
    { t: '상담을 계속하고 매주 한 번 데이트를 한다', eff: { happy: 6, charm: 3 }, tip: '해로', res: '일요일마다 새 약속이 생겼다. 두 사람은 처음 만난 날처럼 웃었다.', set: { crisisDone: 1, stage: 'haero' } },
    { t: '다시 부딪히며 서로를 알아 간다', eff: { happy: 4, iq: 2 }, tip: '늦은 화해', res: '아팠던 이야기를 끝내고 나서야, 서로의 손을 다시 잡았다. 늦었지만 화해였다.', set: { crisisDone: 1, stage: 'late' } }
  ] },

{ id: 'lv7b', amin: 41, amax: 56, scene: 'fall', stamp: '이혼', title: '이혼 후의 첫 아침', need: function (s) { return s.love.crisis === 'divorce' && !s.love.crisisDone; },
  text: '짐을 반만 들고 나온 원룸. 이제 아침밥을 누가 차려 줄 사람도 없다. 홀가분한가 하면, 이상하게 코끝이 시리다.',
  choices: [
    { t: '새로운 사람과 재혼한다', eff: { happy: 4, charm: 3 }, tip: '재혼', res: '새 가족이 생겼다. 집 안에 웃음소리가 다시 들릴 때마다, 인생이 다시 시작되는 기분이었다.', set: { crisisDone: 1, stage: 'remarried', spouse: 3 } },
    { t: '혼자만의 삶을 즐긴다', eff: { happy: 4, iq: 2 }, tip: '독신', res: '주말마다 좋아하는 것을 했다. 혼자여도 인생은 충분히 넓었다.', set: { crisisDone: 1, stage: 'alone_ok' } },
    { t: '첫사랑에게 연락을 해 본다', eff: { charm: 2, happy: 2 }, tip: '재회', res: '문자를 보냈다. 답장이 한참 뒤에 왔다. "나도 가끔 네 생각 했어."', set: { crisisDone: 1, stage: 'reunion' }, flag: 'reunionTry' }
  ] },

{ id: 'lv7c', amin: 40, amax: 55, scene: 'fall', stamp: '냉전', title: '같은 집 다른 방', need: function (s) { return s.love.crisis === 'cold' && !s.love.crisisDone; },
  text: '몇 년째 이어진 냉전. 오늘 밤 창밖에는 비가 내린다. 다른 방에서 기침 소리가 들린다. 문을 두드릴까.',
  choices: [
    { t: '문을 두드리고 오래 이야기한다', eff: { happy: 3, charm: 2 }, tip: '늦은 화해', res: '문 너머로 "밥은 먹었어?"라는 말이 들렸다. 늦었지만, 화해였다.', set: { crisisDone: 1, stage: 'late' } },
    { t: '그냥 참고 잠에 든다', eff: { happy: -2, body: -1 }, tip: '표면 유지', res: '수십 년이 지나도록 그 방문은 열리지 않았다. 옆자리의 숨소리는 계속 멀었다.', set: { crisisDone: 1, stage: 'cold' } }
  ] },

{ id: 'lv8', amin: 50, amax: 60, scene: 'love', stamp: '재회', title: '{sinceLove} 만의 연락', need: function (s) { return (s.love.path === 'miss' || s.love.path === 'study') && !s.love.ending && s.love.stage !== 'married' && !s.flags.lv8; },
  text: '집 문 앞에 오래된 편지 한 통이 꽂혀 있었다. 봉투 앞에 적힌 글씨는 {sinceLove}가 지나도 그대로다.',
  choices: [
    { t: '그 사람을 만나러 간다', eff: { happy: 6, charm: 2 }, tip: '재회', res: '만나자마자 두 사람은 오래 웃었다. 그날의 봄이 다시 찾아온 것 같았다.', set: { stage: 'reunion' }, flag: 'lv8' },
    { t: '편지만 읽고 마음을 접는다', eff: { iq: 2, happy: 1 }, tip: '여운', res: '편지를 서랍에 넣어 두었다. 지나간 봄은 그렇게 따뜻한 채로 남았다.', set: { stage: 'alone_ok' }, flag: 'lv8' }
  ] },

{ id: 'lv9', amin: 62, amax: 72, scene: 'love', stamp: '한강', title: '노년의 손', need: function (s) { return s.love.crisisDone && !s.flags.lv9 && !s.love.ending; },
  text: '한강 벤치에 나란히 앉았다. 해가 지고 강물이 붉게 물든다. 오래된 손이 네 손 위에 놓인다.',
  choices: [
    { t: '손을 꼭 잡는다', eff: { happy: 5, body: 2 }, tip: '함께', res: '두 손의 주름이 겹쳤다. 세월이 준 것 중 제일 좋은 것이 이것이다.', flag: 'lv9' },
    { t: '옛날 이야기를 오래 나눈다', eff: { happy: 5, charm: 2 }, tip: '함께', res: '그날 처음 만난 날 이야기를 다시 꺼냈다. 두 사람은 그걸로 한 시간을 웃었다.', flag: 'lv9' }
  ] },

{ id: 'lv10', amin: 68, amax: 78, scene: 'love', stamp: '마지막 장면', title: '마지막 장면', need: function (s) { return !s.love.ending; },
  text: '창밖 저녁이 깊어간다. 평생을 돌아보면 떠오르는 얼굴이 한두 개다. 그 얼굴이 지금 네 옆에 있나, 아니면 어디선가 살아가고 있나.',
  choices: [
    { t: '옆에 있는 사람의 손을 잡는다', eff: { happy: 5 }, tip: '곁에', res: '그 사람이 잠깐 웃었다. 이 한 장면으로 평생이 정리되는 기분이다.', flag: 'lv10' },
    { t: '지나간 사람들의 얼굴을 떠올린다', eff: { happy: 3, iq: 2 }, tip: '추억', res: '많은 이름이 스쳐 갔다. 그 이름들 하나하나가 내 인생이었다.', flag: 'lv10' }
  ] }

];
