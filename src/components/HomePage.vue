<template>
 <div class="home-wrapper">
  <!-- ✅ 固定 Header -->
  <div class="header-wrapper">
   <div class="top-left-logo" @click="reloadBackground" style="cursor: pointer;">
    <img :src="jobliLogo" alt="Jobli Logo" />
   </div>
  </div>
  <!-- 主畫面內容 -->
  <main class="home-container">
   <!-- 左側文字 -->
   <div class="left-content">
    <h1 class="slogan">
     工作迷惘時—<br />
     Jobli為你指路
    </h1>
    <p class="description">
     哈囉，我是 Jobli<br />
     工作中感到疲憊，想離開卻又有點迷惘嗎？<br />
     讓我傾聽你的故事，陪你走過這段不確定的時光<br />
     <strong>一起找到前進的方向吧 —</strong>
    </p>
    <div class="btn-group">
     <button class="primary-btn" @click="$emit('goChat')">立即體驗</button>
     <button class="secondary-btn" disabled title="登入功能尚未開放">登入（即將開放）</button>
    </div>
   </div>
  </main>

  <!-- ✅ 固定 Footer -->
  <div class="footer-wrapper">
   <p>© 2025 Jobli. All rights reserved.</p>
  </div>
 </div>
</template>

<script setup>
import { onMounted } from 'vue'
import jobliLogo from '@/assets/jobli-logo.png'
import bgGif from '@/assets/jobli-bg-gif.gif'
import bgPng from '@/assets/jobli-bg.png'
import bgSmallGif from '@/assets/jobli-bg-small-gif.gif'
import bgSmallPng from '@/assets/jobli-bg-small.png'

function reloadBackground() {
 const wrapper = document.querySelector('.home-wrapper')
 if (wrapper) {
  const t = Date.now()
  // 同時設定兩組背景的時間戳，讓 CSS 決定顯示哪一組
  wrapper.style.setProperty('--bg-gif-desktop', `url(${bgGif}?${t})`)
  wrapper.style.setProperty('--bg-png-desktop', `url(${bgPng})`)
  wrapper.style.setProperty('--bg-gif-mobile', `url(${bgSmallGif}?${t})`)
  wrapper.style.setProperty('--bg-png-mobile', `url(${bgSmallPng})`)
 }
}

onMounted(() => {
 reloadBackground()
})

</script>

<style scoped>
/* 整體區塊 */
:global(html, body, #app) {
 margin: 0;
 padding: 0;
 width: 100%;
 height: 100%;
 overflow-y: auto; /* ✅ 讓內容超出時才允許垂直滾動 */
 overflow-x: hidden; /* ✅ 禁止橫向滾動 */
 overscroll-behavior: none;
 scrollbar-width: none;
}

/* 對 Chrome、Edge 隱藏卷軸 */
:global(body::-webkit-scrollbar) {
 display: none;
}

.home-wrapper {
 position: relative;
 border-radius: clamp(10px, 2vw, 20px);
 inset: 0;
 background: #efefef;
 /* 使用 CSS 變數來動態設定背景，預設為桌面版 */
 background-image: var(--bg-gif-desktop), var(--bg-png-desktop);
  background-position: center;
  background-repeat: no-repeat;
  background-size: 100%, 100%; /* 或 cover, contain 根據你的需求調整 */
 display: flex;
 flex-direction: column;
 align-items: flex-start;
 justify-content: flex-start;
 width: 100vw; /* ✅ 寬度佔滿視窗 */
 max-width: 100%;
 height: 100vh; /* ✅ 固定高度為視窗高度 */

 /* ✅ 關鍵修正 - 禁止整頁卷軸 */
 overflow: hidden; /* 整個頁面不要卷軸 */

 box-sizing: border-box;
}

/* 確保所有子層都不撐出視窗 */
.home-wrapper * {
 box-sizing: border-box;
 max-width: 100%;
}

.header-wrapper {
 position: fixed;
 top: 0;
 left: 0;
 width: 100%;
 min-height: 70px; /* ✅ 再縮小一點 */
 z-index: 999;
 background-color: #ffffff; /* header 背景色 */
 pointer-events: auto;
 display: flex;
 align-items: center;
 justify-content: flex-start;
 padding: 0.75rem clamp(2rem, 8vw, 8rem); /* ✅ 減少內距 */
}

/* 左上角 LOGO */
.top-left-logo {
 /* ✅ 移除 absolute 定位，讓它留在 header 內 */
 display: flex;
 align-items: center;
}
.top-left-logo img {
 height: clamp(35px, 3vw, 50px); /* ✅ 縮小 Logo */
}

/* Footer */
.footer-wrapper {
 position: fixed;
 bottom: 0;
 left: 0;
 width: 100%;
 min-height: 70px; /* ✅ 與 header 相同高度 */
 z-index: 999;
 background-color: #ffffff; /* 與 header 相同背景色 */
 pointer-events: auto;
 display: flex;
 align-items: center;
 justify-content: center; /* 置中對齊 */
 padding: 0.75rem clamp(2rem, 8vw, 8rem);
}

.footer-wrapper p {
 margin: 0;
 color: #475569;
 font-size: 0.9rem;
}

/* 中央內容區 */
.home-container {
 flex: 1; /* ✅ 佔滿剩餘空間 */
 display: flex;
 align-items: flex-start;
 justify-content: flex-start;
 width: 100%;
 padding: clamp(2rem, 10vh, 4rem) 2rem 2rem clamp(2rem, 8vw, 8rem);
 overflow-y: auto; /* ✅ 內容區域可以卷軸 */
 overflow-x: hidden;
}

/* 隱藏內容區域的卷軸 */
.home-container::-webkit-scrollbar {
 display: none;
}
.home-container {
 scrollbar-width: none; /* Firefox */
}
.left-content {
 width: min(100%, 900px);
 padding: 0;
 padding-bottom: 100px; /* ✅ 增加底部間距,避免被 footer 擋住 */
 margin-left: 0;
 text-align: left;
}
.slogan {
 margin-top: clamp(80px, 20vh, 250px);
 font-size: clamp(2rem, 3.5vw, 4.5rem); /* ✅ 調整為更穩定的比例 */
 font-weight: 850;
 color: #164b76;
 margin-bottom: clamp(1rem, 2vh, 1.5rem);
 line-height: 1.2;
 letter-spacing: clamp(1px, 0.5vw, 8px);
 font-family: 'Noto Sans TC', 'Noto Sans', sans-serif;
 text-align: left;
}
.description {
 font-size: clamp(0.9rem, 1.2vw, 1.2rem); /* ✅ 調整為更穩定的比例 */
 color: #475569;
 line-height: 1.6;
 margin-bottom: clamp(1.5rem, 3vh, 2rem);
 max-width: min(800px, 90%);
 text-align: left;
}
.btn-group {
 display: flex;
 gap: clamp(0.5rem, 1vw + 0.2rem, 1rem);
 flex-wrap: wrap;
 justify-content: flex-start;
 margin-top: clamp(1rem, 2vh, 2rem);
}
.primary-btn {
 background: linear-gradient(135deg, #ff914d 0%, #ffb84d 50%, #ffd54d 100%); /* ✅ 橘色到黃色漸層 */
 color: white;
 border: none;
 padding: 0.75rem 1.5rem;
 border-radius: 0.75rem;
 font-size: clamp(1rem, 1.2vw, 1.3rem); /* ✅ 調整為更穩定的比例 */
 cursor: pointer;
 transition: all 0.3s ease;
}
.primary-btn:hover {
 background: linear-gradient(135deg, #ff7a26 0%, #ffa726 50%, #ffc426 100%); /* ✅ hover 時更深的橘黃漸層 */
 transform: translateY(-2px); /* ✅ 增加微微上移效果 */
 box-shadow: 0 4px 12px rgba(255, 145, 77, 0.4); /* ✅ 增加陰影效果 */
}
.secondary-btn {
 background-color: #e2e8f0;
 color: #334155;
 border: none;
 padding: 0.75rem 1.5rem;
 border-radius: 0.75rem;
 font-size: clamp(1rem, 1.2vw, 1.3rem); /* ✅ 調整為更穩定的比例 */
 cursor: not-allowed;
}

/* RWD */
/* ✅ 大螢幕時 logo 稍微往右移 */
@media (min-width: 1025px) {
 .header-wrapper {
  padding-left: clamp(2rem, 8vw, 8rem);
  padding-right: clamp(2rem, 8vw, 8rem);
 }
 
 .top-left-logo {
  margin-left: 1rem; /* ✅ logo 往右移一點點 */
 }
 
 .home-container {
  padding-left: clamp(2rem, 8vw, 8rem);
  padding-right: 2rem;
 }
}

/* ✅ 中小螢幕時 logo 置中 */
@media (max-width: 1024px) {
 .header-wrapper {
  justify-content: center;
 }

 .top-left-logo {
  position: static;
  transform: none;
  width: auto;
  text-align: center;
 }
}

@media (max-width: 768px) {
 .home-wrapper {
  /* 切換為手機版背景 */
  background-image: var(--bg-gif-mobile), var(--bg-png-mobile);
  padding: clamp(0.5rem, 2vw, 1rem);
  background-size: 100%; /* ✅ 滿版背景 */
  background-position: center calc(100% - 70px); /* ✅ 背景貼在 footer 上方 */
  min-height: 100vh; /* ✅ 最小高度滿版 */
  align-items: center;
 }

 .header-wrapper {
  padding-top: 0.5rem; /* ← 原本可能是 1.5rem，加大一點讓 logo 下來 */
 }

 .top-left-logo {
  position: relative;
  top: clamp(1rem, 4vh, 1.7rem);
  margin-bottom: clamp(2rem, 6vh, 3rem);
 }


 .top-left-logo img {
  height: clamp(40px, 8vw, 50px);
 }

 .home-container {
  display: flex;
  width: 100%;
  height: 100%;
  padding: 0; /* 移除原本的間距 */
  position: relative;
 }

 .left-content {
  display: flex;
  flex-direction: column;
  justify-content: center; /* 垂直置中整塊內容 */
  align-items: flex-start; /* 內容靠左對齊 */

  /* ✅ 框架在畫面中稍微偏右置中 */
  margin: 0 auto;
  margin-right: 5%; /* ✅ 右側留白較少，讓框架稍微偏右 */
  width: 85%; /* ✅ 使用百分比寬度 */
  max-width: 500px; /* 最大寬度限制 */

  text-align: left; /* 文字靠左 */
  box-sizing: border-box;
 }

 .slogan {
  font-size: clamp(1.8rem, 5vw, 2.8rem); /* ✅ 手機版調整為更穩定的比例 */
  line-height: 1.2;
  margin-bottom: 0.8rem;
  width: 100%;
 }

 .description {
  font-size: clamp(0.85rem, 3.2vw, 1rem); /* ✅ 手機版調整為更穩定的比例 */
  line-height: 1.6;
  width: 100%;
  max-width: 100%;
 }

 .btn-group {
  justify-content: center; /* ✅ 按鈕置中 */
  width: 100%;
  margin-top: 0.5rem;
  gap: 0.5rem;
  flex-wrap: wrap;
  padding: 0; /* ✅ 移除按鈕群組的內距 */
 }

 .primary-btn,
 .secondary-btn {
  font-size: clamp(0.9rem, 3.2vw, 1rem); /* ✅ 手機版按鈕文字調整為更穩定的比例 */
  padding: 0.6rem 1.2rem;
  white-space: nowrap; /* 防止按鈕文字換行 */
  margin: 0; /* ✅ 移除按鈕本身的外距 */
 }
}

@media (max-height: 700px) and (max-width: 768px) {
 .home-wrapper {
  background-image: url('../assets/jobli-bg-transparent.png');
  background-size: 100%, 100%; /* ✅ 保持與其他背景相同的尺寸 */
  background-position: center calc(100% - 70px); /* ✅ 與手機版保持相同位置 */
  background-repeat: no-repeat;
  min-height: 100vh; /* ✅ 保持滿版 */
 }
}

/* 平板版低高度 */
@media (max-height: 700px) and (min-width: 768px) and (max-width: 1024px) {
 .home-wrapper {
  background-image: url('../assets/jobli-bg-transparent.png');
  background-size: 80%, 80%; /* ✅ 圖片縮小到 80% */
  background-position: bottom; /* ✅ 平板版靠底部 */
  background-repeat: no-repeat;
  min-height: 100vh; /* ✅ 保持滿版 */
 }
 
 /* 讓文字往上移 */
 .slogan {
  margin-top: 10vh !important; /* ✅ 減少上方間距 */
 }
 
 .left-content {
  padding-bottom: 50px !important; /* ✅ 減少底部間距 */
 }
}

/* 桌面版低高度 */
@media (max-height: 700px) and (min-width: 1025px) {
 .home-wrapper {
  background-image: url('../assets/jobli-bg-transparent.png');
  background-size: 100%, 100%; /* ✅ 保持與其他背景相同的尺寸 */
  background-position: center; /* ✅ 桌面版置中 */
  background-repeat: no-repeat;
  min-height: 100vh; /* ✅ 保持滿版 */
 }
}

/* 平板適配 - 涵蓋所有 iPad 尺寸 */
@media (min-width: 768px) and (max-width: 1024px) {
 .home-wrapper {
  /* 切換為手機版背景 */
  background-image: var(--bg-gif-mobile), var(--bg-png-mobile);
  background-size: 100%; /* ✅ 滿版背景 */
  background-position: bottom;
  padding: 1.5rem 0;
  min-height: 100vh; /* ✅ 保持滿版 */
 }
 .top-left-logo {
  left: clamp(2rem, 6vw, 6rem) !important;
 }
 .home-container {
  padding-left: clamp(2rem, 6vw, 6rem) !important;
  margin-top: 2rem;
 }
 .slogan {
  margin-top: 15vh; /* ✅ 減少上方間距，避免壓到圖片 */
  font-size: clamp(2.5rem, 3.8vw, 3.8rem); /* ✅ 平板版調整為更穩定的比例 */
 }
 .left-content {
  min-width: auto;
  width: 100%;
  padding-bottom: 200px; /* ✅ 增加底部間距，避免內容壓到底部圖片 */
 }
}

/* 大螢幕適配 */
@media (min-width: 1441px) {
 .top-left-logo {
  left: 8rem !important;
 }
 .home-container {
  padding-left: 8rem !important;
 }
 .slogan {
  font-size: clamp(4rem, 4.5vw, 5.5rem); /* ✅ 大螢幕調整為更穩定的比例 */
 }
}
</style>
