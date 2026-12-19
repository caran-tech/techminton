/* ==========================================================================
   태전테크민턴 홈페이지 설정 — 값 하나만 바꾸면 바로 반영됩니다.
   ==========================================================================
   FREE_TRIAL_ENABLED : 무료 체험 신청 버튼 ON / OFF 스위치
     · true  → [입관 상담 신청] + [무료 체험 신청] 버튼을 모두 표시
     · false → [무료 체험 신청] 버튼을 모두 숨김 (입관 상담 버튼만 표시,
               레이아웃은 자동으로 넓게 채워집니다)

   무료 체험 버튼이 들어 있는 요소에는 모두  data-free-trial  속성이 붙어 있고,
   <html data-free-trial="on|off"> 값에 따라 CSS가 보임/숨김을 처리합니다.

   ▶ 2단계 관리자 화면(Firebase)에서 켜고 끄기:
     설정 문서(예: config/site)의 freeTrialEnabled 값을 읽어서
       window.TM.setFreeTrial(true)  또는  window.TM.setFreeTrial(false)
     를 호출하면 즉시 반영됩니다. (값을 읽기 전 기본값은 아래 상수)
     페이지가 열리기 전에 바꾸려면
       window.TECHMINTON_CONFIG.FREE_TRIAL_ENABLED = false;
     를 config.js 로드 뒤에 실행하면 됩니다.
   ========================================================================== */
window.TECHMINTON_CONFIG = {
  FREE_TRIAL_ENABLED: true
};

(function () {
  'use strict';

  /* html[data-free-trial] 값을 on/off 로 맞춘다 */
  function apply(enabled) {
    document.documentElement.setAttribute('data-free-trial', enabled === false ? 'off' : 'on');
  }

  window.TM = window.TM || {};
  window.TM.setFreeTrial = apply;
  window.TM.getFreeTrial = function () {
    return document.documentElement.getAttribute('data-free-trial') !== 'off';
  };

  /* 기본값 적용 (config.js는 <head>에서 바로 실행되어 깜빡임 없이 반영) */
  apply(window.TECHMINTON_CONFIG.FREE_TRIAL_ENABLED !== false);
})();
