<template>
  <div class="app">
    <div class="header-wrapper">
      <div class="top-left-logo" @click="goBack" style="cursor: pointer">
        <img :src="jobliLogo" alt="Jobli Logo" />
      </div>
      <div class="header-actions">
        <button
          class="header-icon-btn"
          @click="goBack"
          title="回上一頁"
          aria-label="回上一頁"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M15 19l-7-7 7-7"
            />
          </svg>
        </button>
        <button
          class="header-icon-btn"
          @click="resetChat"
          title="重新聊天"
          aria-label="重新聊天"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
            />
          </svg>
        </button>
      </div>
    </div>

    <main
      class="main"
      :class="{ animated: isFocused, 'end-mode': isEndMode }"
      :style="backgroundStyle"
      @click="handleBackgroundClick"
    >
      <div class="center" @click.stop>
        <div class="welcome-message" :class="{ colorful: isFocused }">
          <div class="welcome-greeting">
            你好 我是
            <span class="brand-name">
              <span class="letter-j">J</span><span class="letter-o">o</span
              ><span class="letter-b">b</span><span class="letter-l">l</span
              ><span class="letter-i">i</span>
            </span>
          </div>
          <div class="welcome-subtitle">跟我說說你在工作上遇到的煩心事吧</div>
        </div>

        <div
          class="chat-history"
          ref="chatHistoryRef"
          @click="handleChatClick"
          :class="{ 'end-mode-active': isEndMode }"
          :style="
            lockChatBox || isEndMode
              ? {
                  height: endOverlaySize.height + 'px',
                  minHeight: endOverlaySize.height + 'px',
                  maxHeight: endOverlaySize.height + 'px',
                  flex: '0 0 auto',
                }
              : {}
          "
        >
          <!-- 結束並離開覆層 -->
          <div v-if="isEndMode" class="end-panel-wrapper"
            :style="{
              backgroundImage: 'url(' + endingCoverBg + ')',
              backgroundSize: 'cover',
              backgroundPosition: 'center',
              backgroundRepeat: 'no-repeat',
            }"
          >
            <div class="end-panel"></div>
            <div class="end-bottom">
              <p class="end-subtitle">將在 {{ countdown }} 秒後返回主畫面</p>
            </div>
          </div>
          <div class="messages-container" ref="messagesContainer">
            <div
              v-for="(message, index) in chatHistory"
              :key="index"
              :class="['message', message.role]"
            >
              <div class="message-header" v-if="message.role === 'user'">
                <button
                  class="edit-btn"
                  @click="startEdit(index)"
                  v-if="!message.isEditing && index > lastAnalyzedIndex"
                  title="編輯訊息"
                >
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path
                      d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"
                    ></path>
                    <path
                      d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"
                    ></path>
                  </svg>
                </button>
              </div>
              <div
                v-if="message.role === 'user' && message.isEditing"
                class="message-edit-wrapper"
              >
                <textarea
                  v-model="message.editContent"
                  class="message-edit-input"
                  @keydown.enter.exact="saveEdit(index)"
                  @keydown.esc="cancelEdit(index)"
                  @input="handleEditInput"
                  ref="editInputs"
                ></textarea>
                <div class="message-edit-actions">
                  <button class="save-edit-btn" @click="saveEdit(index)">
                    儲存
                  </button>
                  <button class="cancel-edit-btn" @click="cancelEdit(index)">
                    取消
                  </button>
                </div>
              </div>
              <div
                v-else
                class="message-content"
                v-html="message.content"
              ></div>
              <div
                v-if="message.role === 'assistant' && message.links?.length"
                class="message-links"
              >
                <a
                  v-for="link in message.links"
                  :key="link.url"
                  :href="link.url"
                  target="_blank"
                  class="reference-link"
                >
                  {{ link.title }}
                </a>
              </div>
            </div>
            <div v-if="isLoading" class="loading-indicator">
              <div class="typing-dots">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>

          <div
            class="input-actions"
            v-if="
              ((!hasAnalyzed && !isJobSearchMode) || isJobSearchMode) &&
              !isEndMode
            "
          >
            <!-- 輸入區域 -->
            <div
              ref="inlineInput"
              class="inline-input"
              contenteditable="true"
              @keydown="handleKeydown"
              @input="handleInput"
              @focus="handleInputFocus"
              :data-placeholder="
                isJobSearchMode
                  ? '請描述您的工作需求...'
                  : chatHistory.length === 0
                  ? '點擊這裡開始輸入...'
                  : '繼續輸入...'
              "
            ></div>

            <!-- 工作搜尋模式的按鈕 -->
            <template v-if="isJobSearchMode">
              <button
                v-if="query.trim()"
                id="jobSearchSendBtn"
                class="send-btn"
                @click="appendJobRequirement"
                :disabled="isLoading"
              >
                <svg viewBox="0 0 24 24" fill="currentColor">
                  <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" />
                </svg>
                <span>送出</span>
              </button>
              <button v-else id="jobSearchHintBtn" class="hint-btn" disabled>
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <path
                    d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
                <span>輸入需求後 AI 會自動分析</span>
              </button>
            </template>

            <!-- 一般模式的按鈕 -->
            <template v-else>
              <button
                v-if="query.trim()"
                id="normalSendBtn"
                class="send-btn"
                @click="search"
                :disabled="isLoading"
              >
                <svg viewBox="0 0 24 24" fill="currentColor">
                  <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" />
                </svg>
                <span>送出</span>
              </button>
              <button
                v-else-if="chatHistory.length > 0"
                id="normalAnalyzeBtn"
                class="analyze-btn"
                @click="analyze"
                :disabled="isLoading"
              >
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <path
                    d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
                  />
                </svg>
                <span>完成並分析</span>
              </button>
            </template>
          </div>
        </div>

        <p class="hint">
          {{
            isLoading
              ? "正在分析對話..."
              : isJobSearchMode
              ? "提示：AI 會自動分析您的需求並在資訊完整時開始搜尋"
              : "提示：按 Enter 送出訊息，Shift+Enter 換行；完成後點「完成並分析」"
          }}
        </p>
      </div>
    </main>

    <transition name="fade">
      <div v-if="toastMsg" class="toast">{{ toastMsg }}</div>
    </transition>

    <!-- 履歷投遞彈窗 -->
    <transition name="modal-fade">
      <div
        v-if="showResumeModal"
        class="modal-overlay"
        @click.self="closeResumeModal"
      >
        <div class="modal-container">
          <div class="modal-header">
            <button class="modal-close-btn" @click="closeResumeModal">
              <svg
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M6 18L18 6M6 6l12 12"></path>
              </svg>
            </button>
            <div class="modal-header-content">
              <h2 class="modal-title">{{ resumeModalData.jobTitle }}</h2>
              <p class="modal-subtitle">{{ resumeModalData.company }}</p>
            </div>
          </div>

          <div class="modal-body">
            <!-- 1. 您的姓名 -->
            <div class="form-group">
              <label class="form-label">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  style="width: 18px; height: 18px"
                >
                  <path
                    d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
                  ></path>
                </svg>
                您的姓名
              </label>
              <input
                v-model="userName"
                type="text"
                class="form-input"
                placeholder="例如：陳小明"
              />
              <small class="form-hint">將顯示在寄件者名稱</small>
            </div>

            <!-- 2. 收件人電子郵件 -->
            <div class="form-group">
              <label class="form-label">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  style="width: 18px; height: 18px"
                >
                  <path
                    d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
                  ></path>
                </svg>
                收件人電子郵件
              </label>
              <input
                v-model="resumeModalData.recruiterEmail"
                type="email"
                class="form-input"
                placeholder="hr@company.com"
              />
            </div>

            <!-- 3. 上傳履歷 (PDF only, 25MB) -->
            <div class="form-group">
              <label class="form-label">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  style="width: 18px; height: 18px"
                >
                  <path
                    d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4m14-7l-5-5m0 0L7 8m5-5v12"
                  ></path>
                </svg>
                上傳履歷檔案 (選填)
              </label>
              <div class="file-upload-wrapper">
                <input
                  type="file"
                  ref="fileInput"
                  @change="handleFileUpload"
                  accept=".pdf"
                  class="file-input"
                  id="resume-file"
                />
                <label for="resume-file" class="file-upload-label">
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path
                      d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"
                    ></path>
                  </svg>
                  <span v-if="!resumeFile">選擇檔案</span>
                  <span v-else class="file-name">{{ resumeFile.name }}</span>
                </label>
              </div>
              <small class="form-hint"
                >檔案上限
                25MB。若包含作品集，建議上傳至雲端並於內文附上連結。</small
              >
            </div>

            <!-- 4. 職缺資訊顯示 (唯讀) -->
            <div class="form-group">
              <label class="form-label">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  style="width: 18px; height: 18px"
                >
                  <path
                    d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2 2v2m4 6h.01M5 20h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
                  ></path>
                </svg>
                職缺資訊
              </label>
              <div class="job-info-display">
                <p><strong>職缺：</strong>{{ resumeModalData.jobTitle }}</p>
                <p><strong>公司：</strong>{{ resumeModalData.company }}</p>
              </div>
            </div>

            <!-- 5. 聯絡人資訊 (選填) -->
            <div class="form-group">
              <label class="form-label">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  style="width: 18px; height: 18px"
                >
                  <path
                    d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
                  ></path>
                </svg>
                聯絡人資訊 (選填)
              </label>
              <div
                style="
                  display: grid;
                  grid-template-columns: 1fr 1fr;
                  gap: 0.75rem;
                "
              >
                <input
                  v-model="contactName"
                  type="text"
                  class="form-input"
                  placeholder="姓氏 (例: 王)"
                />
                <input
                  v-model="contactTitle"
                  type="text"
                  class="form-input"
                  placeholder="稱謂 (例: HR)"
                />
              </div>
            </div>

            <!-- 6. AI 生成求職信按鈕 -->
            <div
              class="form-group"
              style="text-align: center; margin-top: 1.5rem"
            >
              <button
                class="ai-generate-btn"
                @click="generateCoverLetterFromResume"
                :disabled="isGenerating"
                style="width: 100%; max-width: 300px"
              >
                <svg
                  v-if="!isGenerating"
                  viewBox="0 0 24 24"
                  fill="currentColor"
                >
                  <path d="M13 10V3L4 14h7v7l9-11h-7z"></path>
                </svg>
                <div v-else class="spinner"></div>
                {{ isGenerating ? "生成中..." : "AI 生成求職信" }}
              </button>
            </div>

            <!-- 7. 生成結果預覽 -->
            <div
              v-if="coverLetterGenerated"
              class="form-group"
              style="
                margin-top: 1.5rem;
                padding-top: 1.5rem;
                border-top: 2px solid #e5e7eb;
              "
            >
              <label class="form-label">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  style="width: 18px; height: 18px"
                >
                  <path
                    d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
                  ></path>
                </svg>
                Email 標題
              </label>
              <input v-model="emailSubject" type="text" class="form-input" />
            </div>

            <div v-if="coverLetterGenerated" class="form-group">
              <label class="form-label">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  style="width: 18px; height: 18px"
                >
                  <path
                    d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                  ></path>
                </svg>
                Email 內文 (可編輯)
              </label>
              <textarea
                v-model="coverLetterContent"
                class="form-textarea"
                rows="12"
              ></textarea>
            </div>
          </div>

          <div class="modal-footer">
            <button class="modal-btn cancel-btn" @click="closeResumeModal">
              取消
            </button>
            <button
              class="modal-btn submit-btn"
              @click="confirmSubmit"
              :disabled="!canSubmitEmail"
            >
              <svg
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path
                  d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
                ></path>
              </svg>
              確認送出
            </button>
          </div>
        </div>
      </div>
    </transition>

    <div class="footer-wrapper">
      <p>© 2025 Jobli. All rights reserved.</p>
    </div>
  </div>
</template>

<script setup>
import {
  ref,
  onMounted,
  onUnmounted,
  nextTick,
  defineEmits,
  computed,
} from "vue";
import bgGif from "@/assets/chatpage_bg_gif.gif";
import bgGifCp from "@/assets/chatpage_bg_cp_gif.gif";
import jobliLogo from "@/assets/jobli-logo.png";
import homeGifDesktop from "@/assets/jobli-bg-gif.gif";
import homeGifMobile from "@/assets/jobli-bg-small-gif.gif";
import endingCoverBg from "@/assets/ending_cover_bg.png";

const emit = defineEmits(["goBack"]);

const query = ref("");
const isFocused = ref(false);
const isLoading = ref(false);
// 結束並離開相關狀態
const isEndMode = ref(false);
const END_COUNTDOWN_SECONDS = 50; // ← 調整倒數跳轉秒數只需修改這個常數
const countdown = ref(END_COUNTDOWN_SECONDS); // 結束覆層倒數計時
let countdownTimerId = null;
let declineCountdownTimerId = null; // 拒絕工作推薦的計時器
// 按下結束前的聊天框尺寸（用於固定覆層外框）
const endOverlaySize = ref({ width: 0, height: 0 });
// 清空前鎖定對話框高度
const lockChatBox = ref(false);
// 結束覆層背景 GIF（主畫面）
const endGifTimestamp = ref(Date.now());
const endGifLoaded = ref(false);
const endGifUrl = computed(
  () =>
    (windowWidth.value <= 768 ? homeGifMobile : homeGifDesktop) +
    "?" +
    endGifTimestamp.value
);

const chatHistory = ref([]);
const chatHistoryRef = ref(null);
const inlineInput = ref(null);
const messagesContainer = ref(null);
const editInputs = ref([]);
const isEditing = ref(false);
const hasAnalyzed = ref(false); // 追蹤是否已經分析過
const lastAnalyzedIndex = ref(-1); // 記錄最後一次分析時的訊息索引
const jobRequirements = ref(""); // 工作需求暫存字串
const isJobSearchMode = ref(false); // 是否在工作搜尋模式
const jobSearchContext = ref({}); // 職缺搜尋對話上下文
const gifTimestamp = ref(Date.now()); // GIF 時間戳,用於強制重新載入
// 抑制下一次自動滾動到底部（用於顯示職缺結果時避免被 finally 的 scroll 覆蓋）
const suppressNextAutoScroll = ref(false);
const isTyping = ref(false); // 是否正在逐字顯示
const currentTypingIndex = ref(-1); // 當前正在逐字顯示的訊息索引

// 履歷投遞彈窗相關狀態
const showResumeModal = ref(false);
const resumeModalData = ref({
  jobTitle: "",
  company: "",
  recruiterEmail: "",
  jobUrl: "",
});
const resumeFile = ref(null);
const fileInput = ref(null);
const coverLetterContent = ref(""); // 求職信內容
const isGenerating = ref(false);

// mail.html 整合相關狀態
const userName = ref(""); // 使用者姓名
const contactName = ref(""); // 聯絡人姓氏
const contactTitle = ref("HR"); // 聯絡人稱謂
const emailSubject = ref(""); // Email 標題
const coverLetterGenerated = ref(false); // 是否已生成求職信
const currentResumeFilename = ref(""); // 當前上傳的履歷檔名

// 追蹤當前螢幕尺寸,用於動態切換背景圖
const windowWidth = ref(window.innerWidth);
const gifPreloaded = ref(false); // 追蹤 GIF 是否已預載完成

// 動態背景樣式：當 isFocused 時顯示 GIF，帶時間戳強制重新載入
const backgroundStyle = computed(() => {
  if (!isFocused.value || !gifPreloaded.value) return {};
  const isMobile = windowWidth.value <= 1024;
  const gifUrl = isMobile ? bgGifCp : bgGif;
  return {
    backgroundImage: `url(${gifUrl}?t=${gifTimestamp.value})`,
    backgroundSize: "100% 100%",
    backgroundPosition: "center bottom",
    backgroundRepeat: "no-repeat",
  };
});

// 計算是否可以送出Email（允許無附件，但需有姓名、收件人、內容、標題）
const canSubmitEmail = computed(() => {
  return !!(
    userName.value.trim() &&
    resumeModalData.value.recruiterEmail &&
    coverLetterContent.value.trim() &&
    emailSubject.value.trim() &&
    coverLetterGenerated.value
  );
});

// 預載 GIF 圖片
function preloadGif() {
  const isMobile = windowWidth.value <= 1024;
  const gifUrl = isMobile ? bgGifCp : bgGif;
  const img = new Image();
  img.onload = () => {
    gifPreloaded.value = true;
    // GIF 預載完成後才顯示
    isFocused.value = true;
  };
  img.src = `${gifUrl}?t=${gifTimestamp.value}`;
}

function handleInputFocus() {
  // 點擊輸入框時預載並顯示 GIF
  if (!gifPreloaded.value) {
    preloadGif();
  } else {
    isFocused.value = true;
  }
}

const toastMsg = ref("");
let timer = null;
function toast(msg) {
  clearTimeout(timer);
  toastMsg.value = msg;
  timer = setTimeout(() => (toastMsg.value = ""), 1600);
}

function escapeHtml(unsafe) {
  return unsafe
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

// 逐字顯示函數
async function typeWriterEffect(content, messageIndex) {
  isTyping.value = true;
  currentTypingIndex.value = messageIndex;

  // 處理 HTML 標籤，將內容分解為文字和標籤
  const parts = [];
  const tempDiv = document.createElement("div");
  tempDiv.innerHTML = content;

  // 遞迴處理節點
  function processNode(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      // 文字節點：逐字添加
      const text = node.textContent;
      for (let i = 0; i < text.length; i++) {
        parts.push({ type: "char", content: text[i] });
      }
    } else if (node.nodeType === Node.ELEMENT_NODE) {
      // 元素節點：保留標籤結構
      const tagName = node.tagName.toLowerCase();
      const attrs = Array.from(node.attributes)
        .map((attr) => `${attr.name}="${attr.value}"`)
        .join(" ");

      parts.push({
        type: "tag",
        content: `<${tagName}${attrs ? " " + attrs : ""}>`,
      });

      // 處理子節點
      for (const child of node.childNodes) {
        processNode(child);
      }

      parts.push({ type: "tag", content: `</${tagName}>` });
    }
  }

  for (const child of tempDiv.childNodes) {
    processNode(child);
  }

  // 逐步顯示
  let displayedContent = "";
  for (let i = 0; i < parts.length; i++) {
    const part = parts[i];

    if (part.type === "char") {
      // 逐字顯示文字
      displayedContent += part.content;
      chatHistory.value[messageIndex].content = displayedContent;

      // 延遲時間：中文字符稍慢，英文和符號較快
      const isChinese = /[\u4e00-\u9fa5]/.test(part.content);
      const delay = isChinese ? 50 : 30;

      await new Promise((resolve) => setTimeout(resolve, delay));
      await scrollToBottom();
    } else {
      // 標籤立即添加
      displayedContent += part.content;
      chatHistory.value[messageIndex].content = displayedContent;
    }
  }

  isTyping.value = false;
  currentTypingIndex.value = -1;
}

async function search() {
  if (!query.value.trim() || isLoading.value) return;

  const userMessage = query.value.trim();
  chatHistory.value.push({
    role: "user",
    content: escapeHtml(userMessage),
    rawContent: userMessage,
    isEditing: false,
    editContent: "",
  });

  query.value = "";

  // 清空 contenteditable
  if (inlineInput.value) {
    inlineInput.value.innerText = "";
  }

  try {
    // 滾動到底部
    await scrollToBottom();

    // 僅儲存訊息到 chat server (/api/chat)
    const saveResp = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: userMessage }),
    });

    if (!saveResp.ok) {
      const errBody = await saveResp.text();
      throw new Error(`儲存對話失敗: ${saveResp.status} ${errBody}`);
    }

    await scrollToBottom();
  } catch (error) {
    console.error("Error:", error);
    toast("儲存訊息失敗，請稍後再試");
  }
}

// 分析按鈕：呼叫 /api/analyze
async function analyze() {
  if (isLoading.value || chatHistory.value.length === 0) return;

  // 記錄分析前的最後一個使用者訊息索引
  for (let i = chatHistory.value.length - 1; i >= 0; i--) {
    if (chatHistory.value[i].role === "user") {
      lastAnalyzedIndex.value = i;
      break;
    }
  }

  // 鎖定按鈕，防止重複點擊
  isLoading.value = true;
  await scrollToBottom();

  await new Promise((resolve) => setTimeout(resolve, 1000));

  try {
    const analyzeResp = await fetch("/api/analyze", { method: "POST" });
    if (!analyzeResp.ok) {
      const errBody = await analyzeResp.text();
      throw new Error(`分析失敗: ${analyzeResp.status} ${errBody}`);
    }
    const analysis = await analyzeResp.json();

    // (下方的 HTML 組合邏輯... 完全保持不變)
    chatHistory.value.push({
      role: "scroll-hint",
      content:
        "------------------- 向下滑動查看完整分析結果 -------------------",
    });
    await nextTick();

    let assistantHtml = "";
    if (analysis.error) {
      assistantHtml = `<b>分析失敗：</b> ${escapeHtml(
        analysis.error.toString()
      )}`;
    } else {
      // Build HTML identical to index.html layout
      let riskColor = "text-gray-700",
        riskBg = "bg-gray-100";
      if (analysis.predicted_risk_group === "High_Risk") {
        riskColor = "text-red-800";
        riskBg = "bg-red-100";
      } else if (analysis.predicted_risk_group === "Medium_Risk") {
        riskColor = "text-yellow-800";
        riskBg = "bg-yellow-100";
      } else if (analysis.predicted_risk_group === "Low_Risk") {
        riskColor = "text-green-800";
        riskBg = "bg-green-100";
      }

      // 轉換風險等級為壓力程度文字
      let stressLevel = "N/A";
      if (analysis.predicted_risk_group === "High_Risk") {
        stressLevel = "嚴重";
      } else if (analysis.predicted_risk_group === "Medium_Risk") {
        stressLevel = "中等";
      } else if (analysis.predicted_risk_group === "Low_Risk") {
        stressLevel = "輕微";
      }

      // 定義各維度的描述詞
      const dimDescriptions = {
        fulfillment: "缺乏成就感或自我實現機會",
        organization: "對組織制度或流程感到混亂與無力",
        relationship: "在人際互動中感到緊繃或被忽視",
        environment: "工作環境讓你感到不舒適或壓迫",
        salary: "對薪資與福利感到不滿或不符付出",
        workload: "工作量過重、時間或任務壓力高",
        support: "缺乏主管或同事的支持與協助",
        development: "缺乏成長與發展機會",
        WLB: "工作與生活之間失去平衡",
        economic: "面臨經濟壓力或財務負擔",
      };

      // 計算各維度的壓力分數（困擾程度 × 轉職影響）
      const dims = [
        { key: "fulfillment", name: "成就感" },
        { key: "organization", name: "組織制度" },
        { key: "relationship", name: "人際關係" },
        { key: "environment", name: "工作環境" },
        { key: "salary", name: "薪資待遇" },
        { key: "workload", name: "工作負荷" },
        { key: "support", name: "主管支持" },
        { key: "development", name: "發展機會" },
        { key: "WLB", name: "工作與生活平衡" },
        { key: "economic", name: "經濟壓力" },
      ];

      // 計算每個維度的壓力分數並排序
      const dimScores = dims
        .map((dim) => {
          const severity = analysis[dim.key + "_severity"] ?? 0;
          const effect = analysis[dim.key + "_effect"] ?? 0;
          return {
            key: dim.key,
            name: dim.name,
            score: severity * effect, // 困擾程度 × 轉職影響
            severity: severity,
            effect: effect,
          };
        })
        .sort((a, b) => b.score - a.score); // 由高到低排序

      // 取前三名
      const topThree = dimScores.slice(0, 3);

      // 生成自動句子
      let autoSummary = "";
      if (topThree.length >= 3 && topThree[0].score > 0) {
        const desc1 = dimDescriptions[topThree[0].key] || topThree[0].name;
        const desc2 = dimDescriptions[topThree[1].key] || topThree[1].name;
        const desc3 = dimDescriptions[topThree[2].key] || topThree[2].name;

        // 根據壓力程度選擇不同的開頭語句
        let openingText = "";
        let closingText = "";

        if (stressLevel === "嚴重") {
          openingText = "根據分析，最近讓你感到壓力最大的幾個面向是：";
          closingText =
            "從目前狀況來看，壓力指數已達到嚴重程度，建議優先處理這些問題，以改善整體工作狀況，或是可以考慮看看先停下腳步，好好評估這份工作是否仍適合自己。";
        } else if (stressLevel === "中等") {
          openingText = "根據分析，近期讓你感到有些壓力的部分包括：";
          closingText =
            "建議您再觀望，若這幾個部分能稍作調整，整體壓力狀況會明顯改善。";
        } else if (stressLevel === "輕微") {
          openingText =
            "根據分析，整體狀況相對穩定，但仍可多留意以下幾個面向：";
          closingText = "保持目前的狀態，並持續關注這些面向即可。";
        }

        autoSummary = `<p style="line-height: 1.8; color: #374151;">${openingText}<strong style="background-color: #e5e7eb; padding: 3px 8px; border-radius: 4px;">${desc1}</strong>、<strong style="background-color: #e5e7eb; padding: 3px 8px; border-radius: 4px;">${desc2}</strong>、以及<strong style="background-color: #e5e7eb; padding: 3px 8px; border-radius: 4px;">${desc3}</strong>。${closingText}</p>`;
      }

      // 分析結果的主要內容（不包含按鈕）
      assistantHtml += `
        <div class="p-4 rounded-lg ${riskBg} space-y-2 mb-6">
          <p class="font-semibold" style="font-weight: 700;">整體分析結果</p>
          <p><span class="font-medium">工作壓力指數：</span> <span class="text-2xl font-bold ${riskColor}">${escapeHtml(
        String(analysis.predicted_turnover_score ?? "N/A")
      )}</span> / 10</p>
          <p><span class="font-medium">壓力程度：</span> <span class="text-lg font-bold ${riskColor}">${stressLevel}</span></p>
        </div>
        ${autoSummary}
        <div style="margin-top: 20px; padding-top: 16px; border-top: 1px solid #e5e7eb; text-align: left;">
          <p style="line-height: 0.8; color: #134972; font-weight: 600; margin-bottom: 16px;">若您有轉職的想法，是否需要 <span style="color: #134972; font-weight: 700;">Jobli</span> 為您推薦工作機會？</p>
        </div>
      `;

      /* 各項維度分析 - 暫時隱藏
			assistantHtml += `
        <h3 class="font-semibold text-gray-700 mb-2">各項維度分析 (分數 1-10)</h3>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
      `

			const dims = [
				{ key: 'fulfillment', name: '成就感' },
				{ key: 'organization', name: '組織制度' },
				{ key: 'relationship', name: '人際關係' },
				{ key: 'environment', name: '工作環境' },
				{ key: 'salary', name: '薪資待遇' },
				{ key: 'workload', name: '工作負荷' },
				{ key: 'support', name: '主管支持' },
				{ key: 'development', name: '發展機會' },
				{ key: 'WLB', name: '工作與生活平衡' },
				{ key: 'economic', name: '經濟壓力' }
			]

			dims.forEach((dim) => {
				const severity = analysis[dim.key + '_severity'] ?? 0
				const effect = analysis[dim.key + '_effect'] ?? 0
				assistantHtml += `
          <div class="p-3 bg-white border border-gray-200 rounded-md">
            <p class="font-semibold text-gray-800">${dim.name}</p>
            <div class="flex justify-between mt-1">
              <span class="text-gray-500">困擾程度:</span>
              <span class="font-bold text-gray-700">${escapeHtml(String(severity))}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-500">轉職影響:</span>
              <span class="font-bold text-gray-700">${escapeHtml(String(effect))}</span>
            </div>
          </div>
        `
			})

			assistantHtml += `</div>`
			*/
    }

    // 添加空白訊息，準備逐字顯示
    const messageIndex = chatHistory.value.length;
    chatHistory.value.push({ role: "assistant", content: "", links: [] });
    await nextTick();

    // 使用逐字顯示效果（只顯示分析結果和提示文字）
    await typeWriterEffect(assistantHtml, messageIndex);

    // 逐字顯示完成後，立即添加按鈕區塊
    const buttonTimestamp = Date.now();
    const buttonsHtml = `
          <div id="jobOfferButtons-${buttonTimestamp}" style="display: flex; gap: 16px;">
          <button 
            onclick="window.vueHandleJobOffer(this, ${buttonTimestamp})" id="needJobBtn"
            style="display: flex; align-items: center; gap: 4px; padding: 6px 14px; border-radius: 10px; background: linear-gradient(135deg, #ff914d 0%, #ffb84d 50%, #ffd54d 100%); border: none; cursor: pointer; color: white; font-weight: 600; font-size: 14px; transition: all 0.3s ease;"
            onmouseover="this.style.background='linear-gradient(135deg, #ff7a26 0%, #ffa726 50%, #ffc426 100%)'; this.style.transform='translateY(-1px)'; this.style.boxShadow='0 4px 12px rgba(255, 145, 77, 0.3)'"
            onmouseout="this.style.background='linear-gradient(135deg, #ff914d 0%, #ffb84d 50%, #ffd54d 100%)'; this.style.transform='translateY(0)'; this.style.boxShadow='none'"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width: 16px; height: 16px;">
              <path d="M5 13l4 4L19 7"></path>
            </svg>
            <span>需要</span>
          </button>
          <button 
            onclick="window.vueHandleJobOfferDecline(this, ${buttonTimestamp})"
            style="display: flex; align-items: center; gap: 4px; padding: 6px 14px; border-radius: 10px; background: #f3f4f6; border: none; cursor: pointer; color: #6b7280; font-weight: 600; font-size: 14px; transition: all 0.3s ease;"
            onmouseover="this.style.background='#e5e7eb'; this.style.transform='translateY(-1px)'; this.style.boxShadow='0 4px 12px rgba(0, 0, 0, 0.1)'"
            onmouseout="this.style.background='#f3f4f6'; this.style.transform='translateY(0)'; this.style.boxShadow='none'"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width: 16px; height: 16px;">
              <path d="M6 18L18 6M6 6l12 12"></path>
            </svg>
            <span>不需要</span>
          </button>
          </div>
          <div id="jobOfferResponse-${buttonTimestamp}" style="display: none; margin-top: 12px;"></div>
        `;
    chatHistory.value[messageIndex].content += buttonsHtml;
    await nextTick();

    // 等待 DOM 更新後滾動到"綜合評估"位置
    await nextTick();
    if (messagesContainer.value) {
      // 找到最後一個助理訊息（剛剛加入的分析結果）
      const messages =
        messagesContainer.value.querySelectorAll(".message.assistant");
      const lastMessage = messages[messages.length - 1];
      if (lastMessage) {
        // 滾動到該訊息的頂部
        lastMessage.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }

    hasAnalyzed.value = true; // 標記已經分析過
  } catch (error) {
    console.error("Error:", error);
    toast("分析失敗：" + error.message);
  } finally {
    // 解除按鈕鎖定
    isLoading.value = false;
  }
}

async function scrollToBottom() {
  await nextTick();
  if (suppressNextAutoScroll.value) {
    // 跳過這次自動滾動（只抑制一次）
    suppressNextAutoScroll.value = false;
    return;
  }
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
  }
}

function focusInput() {
  // 只有在不是編輯模式時才 focus 新輸入區域
  if (inlineInput.value && !isLoading.value && !isEditing.value) {
    inlineInput.value.focus();
    // 將游標移到最後
    const range = document.createRange();
    const sel = window.getSelection();
    if (inlineInput.value.childNodes.length > 0) {
      range.setStart(inlineInput.value, inlineInput.value.childNodes.length);
    } else {
      range.setStart(inlineInput.value, 0);
    }
    range.collapse(true);
    sel.removeAllRanges();
    sel.addRange(range);
  }
}

function handleChatClick(e) {
  // 檢查點擊的是否為留言內容
  const clickedMessage = e.target.closest(".message");

  // 如果點擊的是留言，不要 focus 輸入框
  if (clickedMessage) {
    return;
  }

  // 檢查是否正在選取文字
  const selection = window.getSelection();
  if (selection && selection.toString().length > 0) {
    return; // 正在選取文字，不要 focus
  }

  // 如果點擊的是輸入區域本身，也不要處理
  if (e.target === inlineInput.value || e.target.closest(".inline-input")) {
    return;
  }

  // 如果點擊的是空白區域，才 focus
  focusInput();
}

function handleInput(e) {
  const text = e.target.innerText;
  query.value = text;

  // 如果內容被完全清空，重置 contenteditable 以顯示 placeholder
  if (!text.trim()) {
    e.target.innerHTML = "";
    query.value = "";
  }

  // 當輸入內容變化時，保持對話區域滾動到底部
  if (messagesContainer.value && chatHistory.value.length > 0) {
    nextTick(() => {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
    });
  }
}

function handleEditInput(e) {
  // 動態調整編輯框高度
  e.target.style.height = "auto";
  e.target.style.height = e.target.scrollHeight + "px";
}

function startEdit(index) {
  const message = chatHistory.value[index];
  message.editContent = message.rawContent;
  message.isEditing = true;
  isEditing.value = true; // 標記正在編輯

  nextTick(() => {
    if (editInputs.value && editInputs.value[0]) {
      const textarea = editInputs.value[0];
      textarea.focus();
      // 自動調整高度以符合內容
      textarea.style.height = "auto";
      textarea.style.height = textarea.scrollHeight + "px";
      // 將游標移到文字最後
      textarea.selectionStart = textarea.value.length;
      textarea.selectionEnd = textarea.value.length;
    }
  });
}

function saveEdit(index) {
  const message = chatHistory.value[index];
  if (message.editContent.trim()) {
    message.rawContent = message.editContent.trim();
    message.content = escapeHtml(message.editContent.trim());
    message.isEditing = false;
    isEditing.value = false; // 結束編輯
    toast("訊息已更新");
  } else {
    toast("訊息不能為空");
  }
}

function cancelEdit(index) {
  const message = chatHistory.value[index];
  message.isEditing = false;
  isEditing.value = false; // 結束編輯
  message.editContent = "";
}

function goBack() {
  // 離開頁面時關閉動畫
  isFocused.value = false;
  emit("goBack");
}

function handleBackgroundClick() {
  // 點擊背景時,關閉動畫,背景變回 PNG
  isFocused.value = false;
}

function handleKeydown(e) {
  // 按下 Enter 直接送出（Shift+Enter 換行）
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    // 根據當前模式選擇對應的送出函數
    if (isJobSearchMode.value) {
      appendJobRequirement();
    } else {
      search();
    }
  }
}

// 開啟工作搜尋模式
async function handleJobOfferAccept(buttonElement, timestamp) {
  // 找到按鈕容器和回應容器
  const buttonsContainer = buttonElement.closest('div[id^="jobOfferButtons"]');
  const responseContainer = document.getElementById(
    `jobOfferResponse-${timestamp}`
  );

  if (buttonsContainer && responseContainer) {
    // 隱藏按鈕
    buttonsContainer.style.display = "none";
    // 在原位置顯示空內容，準備逐字顯示
    responseContainer.style.display = "block";
    responseContainer.textContent = "";

    // 使用逐字效果顯示訊息
    const message =
      "沒問題 ! Jobli可以協助您一起找看看適合的工作，請輸入您期望的工作需求（例如：職務、地點、薪資要求等）";
    for (let i = 0; i < message.length; i++) {
      responseContainer.textContent += message[i];
      const isChinese = /[\u4e00-\u9fa5]/.test(message[i]);
      const delay = isChinese ? 50 : 30;
      await new Promise((resolve) => setTimeout(resolve, delay));
      await scrollToBottom();
    }
  }

  isJobSearchMode.value = true;
  jobRequirements.value = "";
  jobSearchContext.value = {};

  await nextTick();
  if (inlineInput.value) {
    inlineInput.value.focus();
  }
  await scrollToBottom();
}

// 處理用戶拒絕工作推薦
async function handleJobOfferDecline(buttonElement, timestamp) {
  // 找到按鈕容器和回應容器
  const buttonsContainer = buttonElement.closest('div[id^="jobOfferButtons"]');
  const responseContainer = document.getElementById(
    `jobOfferResponse-${timestamp}`
  );

  if (buttonsContainer && responseContainer) {
    // 隱藏按鈕
    buttonsContainer.style.display = "none";
    // 在原位置顯示空內容，準備逐字顯示
    responseContainer.style.display = "block";
    responseContainer.textContent = "";

    // 使用逐字效果顯示訊息
    const message =
      "了解，祝您工作順利！如果之後需要協助，隨時都可以再來找我。";
    for (let i = 0; i < message.length; i++) {
      responseContainer.textContent += message[i];
      const isChinese = /[\u4e00-\u9fa5]/.test(message[i]);
      const delay = isChinese ? 50 : 30;
      await new Promise((resolve) => setTimeout(resolve, delay));
      await scrollToBottom();
    }

    // 添加倒數計時訊息
    const countdownText = document.createElement("span");
    countdownText.style.color = "#888";
    countdownText.style.marginLeft = "10px";
    responseContainer.appendChild(countdownText);

    // 開始倒數計時
    let countdown = 10;
    countdownText.textContent = `將在${countdown}秒後返回主畫面`;

    // 清除舊的計時器（如果存在）
    if (declineCountdownTimerId) {
      clearInterval(declineCountdownTimerId);
    }

    declineCountdownTimerId = setInterval(() => {
      countdown--;
      if (countdown > 0) {
        countdownText.textContent = `將在${countdown}秒後返回主畫面`;
      } else {
        clearInterval(declineCountdownTimerId);
        declineCountdownTimerId = null;
        // 跳轉回主畫面
        window.location.href = "/";
      }
    }, 1000);
  }

  await nextTick();
  // 滾動到「✅ 為您找到 X 個職缺：」這一行
  if (messagesContainer.value) {
    const anchor = messagesContainer.value.querySelector("#job-results-anchor");
    if (anchor) {
      anchor.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
}

// 註冊全域函數供 HTML 字串中的按鈕使用
window.vueHandleJobOffer = handleJobOfferAccept;
window.vueHandleJobOfferDecline = handleJobOfferDecline;

// ========================
// AI 職缺分析服務呼叫工具
// 增加多端點與重試，避免服務啟動或熱重載瞬間造成的 ECONNREFUSED
// ========================
const aiServiceEndpoints = [
  "http://127.0.0.1:5002/analyze_job_query",
  "http://localhost:5002/analyze_job_query",
];

async function callAiJobService(payload, maxRetries = 3) {
  let lastError = null;
  for (const endpoint of aiServiceEndpoints) {
    for (let attempt = 1; attempt <= maxRetries; attempt++) {
      try {
        console.debug(
          `[AI-Job] 嘗試呼叫 ${endpoint} (第 ${attempt} 次)`,
          payload
        );
        const resp = await fetch(endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        if (!resp.ok) {
          throw new Error(`HTTP ${resp.status}`);
        }
        return await resp.json();
      } catch (err) {
        lastError = err;
        // 若為連線拒絕或網路錯誤，等待後重試
        const msg = String(err.message || "");
        if (
          attempt < maxRetries &&
          /Failed to fetch|ECONNREFUSED|NetworkError/i.test(msg)
        ) {
          await new Promise((r) => setTimeout(r, 500 * attempt));
          continue;
        } else {
          // 跳出內層重試，換下一個端點
          break;
        }
      }
    }
  }
  throw lastError || new Error("AI 職缺分析服務無法連線");
}

// 添加工作需求（使用 AI 分析）
async function appendJobRequirement() {
  if (!query.value.trim() || isLoading.value) return;

  const requirement = query.value.trim();

  // 將需求顯示在對話框中
  chatHistory.value.push({
    role: "user",
    content: escapeHtml(requirement),
    rawContent: requirement,
    isEditing: false,
    editContent: "",
  });

  query.value = "";
  if (inlineInput.value) {
    inlineInput.value.innerText = "";
  }

  scrollToBottom();

  // 顯示載入指示器
  isLoading.value = true;

  try {
    // 呼叫 AI 職缺分析 API（含端點備援與重試）
    const data = await callAiJobService({
      query: requirement,
      context: jobSearchContext.value,
    });

    // 更新對話上下文
    if (data.current_analysis) {
      jobSearchContext.value = data.current_analysis;
    }

    if (data.status === "incomplete") {
      // 資訊不足，顯示 AI 的澄清問題（逐字顯示）
      const messageIndex = chatHistory.value.length;
      chatHistory.value.push({
        role: "assistant",
        content: "",
        links: [],
      });
      await nextTick();
      await typeWriterEffect(
        escapeHtml(data.clarification_question),
        messageIndex
      );
    } else if (data.status === "complete") {
      // 資訊完整，開始搜尋職缺（逐字顯示）
      const messageIndex = chatHistory.value.length;
      chatHistory.value.push({
        role: "assistant",
        content: "",
        links: [],
      });
      await nextTick();
      await typeWriterEffect(
        "好的！我已經理解您的需求，正在為您搜尋合適的職缺...",
        messageIndex
      );

      // 儲存搜尋參數並執行搜尋
      await executeJobSearch(data.search_params);
    } else if (data.error) {
      throw new Error(data.error);
    }
  } catch (error) {
    console.error("[AI-Job] Error:", error);
    const errorContent =
      `❌ 抱歉，職缺分析服務暫時無法使用：${escapeHtml(
        error.message
      )}<br><br>` +
      `診斷建議：<ol style="margin-left:1rem;">` +
      `<li>確認終端機中『職缺確認.py』顯示 Running on 127.0.0.1:5002</li>` +
      `<li>若剛修改程式，等待 1~2 秒熱重載完成後再試</li>` +
      `<li>在 PowerShell 測試：curl -Method POST http://127.0.0.1:5002/analyze_job_query -H 'Content-Type: application/json' -Body '{"query":"測試","context":{}}'</li>` +
      `<li>防火牆或安全軟體是否阻擋 5002 連線</li>` +
      `<li>若使用公司 Proxy，改用 localhost 或 127.0.0.1 另一端點再試</li>` +
      `</ol>`;

    const messageIndex = chatHistory.value.length;
    chatHistory.value.push({
      role: "assistant",
      content: "",
      links: [],
    });
    await nextTick();
    await typeWriterEffect(errorContent, messageIndex);
  } finally {
    isLoading.value = false;
    scrollToBottom();
  }
}

// 執行職缺搜尋
async function executeJobSearch(searchParams) {
  try {
    // 呼叫 Python 爬蟲腳本
    const scriptResponse = await fetch("http://localhost:5003/api/crawl", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(searchParams),
    });

    if (!scriptResponse.ok) {
      throw new Error("爬蟲腳本執行失敗");
    }

    const jobResults = await scriptResponse.json();

    if (jobResults.length === 0) {
      const messageIndex = chatHistory.value.length;
      chatHistory.value.push({
        role: "assistant",
        content: "",
        links: [],
      });
      await nextTick();
      await typeWriterEffect(
        "抱歉，沒有找到符合條件的職缺。請嘗試調整您的搜尋條件。",
        messageIndex
      );
    } else {
      displayJobResults(jobResults);
    }

    // 成功完成一次搜尋後，清空現有搜尋上下文，方便下一次輸入新條件
    jobSearchContext.value = {};
  } catch (error) {
    console.error("Error:", error);
    const messageIndex = chatHistory.value.length;
    chatHistory.value.push({
      role: "assistant",
      content: "",
      links: [],
    });
    await nextTick();
    await typeWriterEffect(
      `取得工作列表失敗：${error.message}<br><br>請確認爬蟲服務（104_scroll.py）正在 5000 埠號上執行。`,
      messageIndex
    );
  }
}

// 顯示工作結果
async function displayJobResults(jobs) {
  let resultHtml = `
    <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 1rem;">
      <div id="job-results-anchor" style="color: #10b981; font-weight: 600;">✅ 為您找到 ${jobs.length} 個職缺：</div>
      <div style="font-size: 0.75rem; color: #9ca3af; font-weight: 400;">資料來源：104人力銀行網站</div>
    </div>
  `;

  resultHtml += `
        <div class="job-results">
            <table class="job-table">
				<colgroup>
					<col style="width:40%" />
					<col style="width:16%" />
					<col style="width:14%" />
					<col style="width:16%" />
					<col style="width:14%" />
				</colgroup>
                <thead>
					<tr>
						<th>職位名稱</th>
						<th>公司名稱</th>
						<th>工作地點</th>
						<th>薪資範圍</th>
						<th>操作</th>
					</tr>
                </thead>
                <tbody>
    `;

  jobs.forEach((job) => {
    resultHtml += `
            <tr>
                <td><strong>${escapeHtml(job.title || "未提供")}</strong></td>
                <td>${escapeHtml(job.company || "未提供")}</td>
                <td style="text-align: center;">${escapeHtml(
                  job.location || "未提供"
                )}</td>
                <td>${escapeHtml(job.salary || "面議")}</td>
                <td style="text-align: center;">
                    <div class="job-actions" style="display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px;">
                        <button 
                            onclick="window.open('${escapeHtml(
                              job.url
                            )}', '_blank')" 
                            style="display: flex; align-items: center; justify-content: center; padding: 8px 8px; border-radius: 10px; font-size: 0.875rem; font-weight: 600; cursor: pointer; transition: all 0.2s; background: white; color: #134972; border: 2px solid #134972; width: 120px; line-height: 1.3; text-align: center; white-space: nowrap;"
                            onmouseover="this.style.background='#f0f7ff'; this.style.transform='translateY(-1px)'; this.style.boxShadow='0 2px 8px rgba(19, 73, 114, 0.15)'"
                            onmouseout="this.style.background='white'; this.style.transform='translateY(0)'; this.style.boxShadow='none'"
                        >前往了解詳情</button>
						${
              job.recruiter
                ? `<button 
							onclick="window.sendResume('${escapeHtml(job.title)}', '${escapeHtml(
                    job.company
                  )}', '${escapeHtml(job.recruiter)}', '${escapeHtml(
                    job.url
                  )}', '${escapeHtml(
                    job.contact_surname || ""
                  )}', '${escapeHtml(job.contact_title || "")}')" 
                            style="display: flex; align-items: center; justify-content: center; padding: 8px 8px; border-radius: 10px; font-size: 0.875rem; font-weight: 600; cursor: pointer; transition: all 0.2s; background: #134972; color: white; border: 2px solid #134972; width: 120px; line-height: 1.3; text-align: center; white-space: nowrap;"
                            onmouseover="this.style.background='#0d3551'; this.style.borderColor='#0d3551'; this.style.transform='translateY(-1px)'; this.style.boxShadow='0 2px 8px rgba(19, 73, 114, 0.3)'"
                            onmouseout="this.style.background='#134972'; this.style.borderColor='#134972'; this.style.transform='translateY(0)'; this.style.boxShadow='none'"
                        >立即投遞履歷</button>`
                : ""
            }
					</div>
                </td>
            </tr>
            <tr class="spacer-top">
                <td colspan="5"></td>
            </tr>
            <tr class="separator-line">
                <td colspan="5"></td>
            </tr>
            <tr class="spacer-bottom">
                <td colspan="5"></td>
            </tr>
        `;
  });

  resultHtml += `
                </tbody>
            </table>
        </div>
		<div style="margin-top: 1rem; padding: 1rem; background: #f0f9ff; border-radius: 8px; color: #0369a1; display: flex; align-items: center; justify-content: flex-start; gap: 8px;">
			<span>💡 <strong>提示：</strong>您可以繼續調整搜尋條件尋找其他職缺，並點擊上方按鈕查看職缺詳情，或</span>
			<button onclick="window.vueEndAndLeave()" class="end-leave-btn-inline" style="background: transparent; color: #134972; border: 2px solid #134972; padding: 8px 16px; border-radius: 8px; font-weight: 600; font-size: 0.875rem; cursor: pointer; transition: all 0.2s; white-space: nowrap; margin-left: 4px;" onmouseover="this.style.background='#134972'; this.style.color='white';" onmouseout="this.style.background='transparent'; this.style.color='#134972';">結束並離開</button>
        </div>
    `;

  // 直接顯示表格，不使用逐字效果
  chatHistory.value.push({
    role: "assistant",
    content: resultHtml,
    links: [],
  });

  // 註冊全域函數
  window.sendResume = (
    jobTitle,
    company,
    recruiter,
    jobUrl,
    contactSurname,
    contactJobTitle
  ) => {
    openResumeModal(
      jobTitle,
      company,
      recruiter,
      jobUrl,
      contactSurname,
      contactJobTitle
    );
  };
  window.vueEndAndLeave = () => {
    endAndLeave();
  };

  await nextTick();
  
  // 下一步會有一次自動滾動到底部（來自上層 finally），這裡先抑制一次
  suppressNextAutoScroll.value = true;

  // 滾動到「✅ 為您找到 X 個職缺：」這一行（僅首次顯示）
  // 使用延遲確保 DOM 完全渲染
  setTimeout(() => {
    if (messagesContainer.value) {
      const anchor = messagesContainer.value.querySelector("#job-results-anchor");
      if (anchor) {
        // 計算錨點相對於容器的位置
        const containerRect = messagesContainer.value.getBoundingClientRect();
        const anchorRect = anchor.getBoundingClientRect();
        const scrollOffset = anchorRect.top - containerRect.top + messagesContainer.value.scrollTop;
        
        // 平滑滾動到錨點位置
        messagesContainer.value.scrollTo({
          top: scrollOffset - 20, // 留 20px 上邊距
          behavior: "smooth"
        });
      }
    }
  }, 100);
}

// 開啟履歷投遞彈窗
function openResumeModal(
  jobTitle,
  company,
  recruiterEmail,
  jobUrl,
  prefContactSurname,
  prefContactTitle
) {
  resumeModalData.value = {
    jobTitle: jobTitle || "職缺",
    company: company || "公司",
    recruiterEmail: recruiterEmail || "",
    jobUrl: jobUrl || "",
  };
  coverLetterContent.value = "";
  resumeFile.value = null;
  userName.value = "";
  contactName.value = (prefContactSurname || "").trim();
  contactTitle.value = (prefContactTitle || "HR").trim() || "HR";
  emailSubject.value = "";
  coverLetterGenerated.value = false;
  currentResumeFilename.value = "";
  if (fileInput.value) {
    fileInput.value.value = "";
  }
  showResumeModal.value = true;
}

// 關閉履歷投遞彈窗
function closeResumeModal() {
  const msg = "確認離開當前履歷編輯嗎?目前內容並不會保存";
  if (window.confirm(msg)) {
    showResumeModal.value = false;
  }
}

// 處理檔案上傳 (PDF 僅，25MB 限制)
function handleFileUpload(event) {
  const file = event.target.files[0];
  if (file) {
    // 檢查檔案大小（25MB）
    const maxSize = 25 * 1024 * 1024;
    if (file.size > maxSize) {
      toast("檔案大小不能超過 25MB");
      event.target.value = "";
      resumeFile.value = null;
      return;
    }
    // 檢查檔案類型（僅 PDF）
    if (file.type !== "application/pdf") {
      toast("僅支援 PDF 格式");
      event.target.value = "";
      resumeFile.value = null;
      return;
    }
    resumeFile.value = file;
    // 重置生成狀態（新檔案需重新生成）
    coverLetterGenerated.value = false;
    emailSubject.value = "";
    coverLetterContent.value = "";
    currentResumeFilename.value = "";
    toast("檔案上傳成功");
  }
}

// AI 生成求職信內容（可無檔案：用職缺/公司/聯絡人/姓名生成）
async function generateCoverLetterFromResume() {
  isGenerating.value = true;

  try {
    if (resumeFile.value) {
      // 有檔案：走上傳 PDF 的生成流程
      const formData = new FormData();
      formData.append("resume_pdf", resumeFile.value);
      formData.append("job_title", resumeModalData.value.jobTitle || "N/A");
      formData.append("company_name", resumeModalData.value.company || "N/A");
      formData.append("contact_name", contactName.value || "N/A");
      formData.append("contact_title", contactTitle.value || "HR");

      const response = await fetch(
        "http://127.0.0.1:5004/api/generate_preview",
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        if (response.status === 413) {
          throw new Error("檔案過大，上傳限制為 25MB");
        }
        throw new Error(data.error || "產生失敗，請檢查伺服器日誌");
      }

      // 更新預覽內容
      emailSubject.value = data.generated.subject;
      coverLetterContent.value = data.generated.body;
      currentResumeFilename.value = data.resume_filename;
      coverLetterGenerated.value = true;
      toast("求職信已生成");
    } else {
      // 無檔案：呼叫簡易生成端點
      const payload = {
        job_title: resumeModalData.value.jobTitle || "N/A",
        company_name: resumeModalData.value.company || "N/A",
        contact_name: contactName.value || "N/A",
        contact_title: contactTitle.value || "HR",
        user_name: userName.value || "",
      };
      const response = await fetch(
        "http://127.0.0.1:5004/api/generate_preview_simple",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      );
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "產生失敗，請檢查伺服器日誌");
      }
      emailSubject.value = data.generated.subject;
      coverLetterContent.value = data.generated.body;
      currentResumeFilename.value = "";
      coverLetterGenerated.value = true;
      toast("求職信已生成（無附件）");
    }
  } catch (error) {
    console.error("生成求職信失敗:", error);
    toast("生成失敗：" + error.message);
  } finally {
    isGenerating.value = false;
  }
}

// 送出前警告確認
function confirmSubmit() {
  if (!canSubmitEmail.value) return;

  const toEmail = resumeModalData.value.recruiterEmail || "(未填)";
  const company = resumeModalData.value.company || "(未填)";
  const jobTitle = resumeModalData.value.jobTitle || "(未填)";
  const filename = currentResumeFilename.value || "無附件";
  const preview =
    emailSubject.value + "\n\n" + (coverLetterContent.value || "(無內文)");

  const msg = `將您的履歷送往：${toEmail}\n公司名稱與崗位：${company} - ${jobTitle}\n附件檔名：${filename}\n\n預覽內容：\n${preview}\n\n是否確認送出？`;
  if (window.confirm(msg)) {
    submitResume();
  }
}

// 送出履歷 (呼叫 email_agent API)
async function submitResume() {
  if (!canSubmitEmail.value) return;

  try {
    // 準備 JSON 資料
    const payload = {
      to_email: resumeModalData.value.recruiterEmail,
      subject: emailSubject.value,
      body: coverLetterContent.value,
      resume_filename: currentResumeFilename.value,
      user_name: userName.value,
    };

    // 呼叫 email_agent API (5004 端口)
    const response = await fetch("http://127.0.0.1:5004/api/send_application", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "寄送失敗");
    }

    toast("Email 寄送成功！");
    closeResumeModal();

    // 重置表單
    resumeFile.value = null;
    coverLetterContent.value = "";
    emailSubject.value = "";
    coverLetterGenerated.value = false;
    currentResumeFilename.value = "";
    userName.value = "";
    contactName.value = "";
    contactTitle.value = "HR";
    if (fileInput.value) {
      fileInput.value.value = "";
    }
  } catch (error) {
    console.error("送出履歷失敗:", error);
    toast("送出失敗：" + error.message);
  }
}

function resetChat() {
  // 停止所有計時器
  if (countdownTimerId) {
    clearInterval(countdownTimerId);
    countdownTimerId = null;
  }
  if (declineCountdownTimerId) {
    clearInterval(declineCountdownTimerId);
    declineCountdownTimerId = null;
  }
  
  query.value = "";
  chatHistory.value = [];
  hasAnalyzed.value = false; // 重置分析狀態
  lastAnalyzedIndex.value = -1; // 重置分析索引
  isJobSearchMode.value = false; // 重置工作搜尋模式
  jobRequirements.value = ""; // 重置工作需求
  jobSearchContext.value = {}; // 重置職缺搜尋上下文
  isEndMode.value = false; // 重置結束模式
  countdown.value = END_COUNTDOWN_SECONDS; // 重置倒數計時
  lockChatBox.value = false; // 解鎖對話框
  endOverlaySize.value = { width: 0, height: 0 }; // 重置覆層尺寸
  // 重置動畫狀態並更新時間戳
  gifTimestamp.value = Date.now();
  gifPreloaded.value = false; // 重置預載狀態,讓下次點擊重新預載
  isFocused.value = false;

  // 清空 contenteditable 輸入框
  if (inlineInput.value) {
    inlineInput.value.innerText = "";
  }

  toast("重新開始聊天");
}

function startEndCountdown() {
  if (countdownTimerId) {
    clearInterval(countdownTimerId);
    countdownTimerId = null;
  }
  countdown.value = END_COUNTDOWN_SECONDS;
  countdownTimerId = setInterval(() => {
    countdown.value -= 1;
    if (countdown.value <= 0) {
      clearInterval(countdownTimerId);
      countdownTimerId = null;
      emit("goBack");
    }
  }, 1000);
}

// 取得 chat-history 的最大容許高度（px）
function getChatMaxHeightPx() {
  if (!chatHistoryRef.value) return 0;
  const el = chatHistoryRef.value;
  const cs = window.getComputedStyle(el);
  const mh = cs.maxHeight;
  // 優先使用 computed 出來的像素值（大多數情況會是 '###px'）
  if (mh && mh !== "none" && mh.endsWith("px")) {
    const px = parseFloat(mh);
    if (!Number.isNaN(px)) return Math.round(px);
  }
  // 若未取得像素，回退為目前可見高度與捲動高度的上限
  const rectH = Math.round(el.getBoundingClientRect().height);
  const offsetH = el.offsetHeight || 0;
  const scrollH = el.scrollHeight || 0;
  return Math.max(rectH, offsetH, scrollH);
}

function preloadEndGif() {
  endGifLoaded.value = false;
  endGifTimestamp.value = Date.now();
  const img = new Image();
  img.onload = () => {
    endGifLoaded.value = true;
  };
  img.src = endGifUrl.value;
}

function endAndLeave() {
  // 記錄對話框最大容許高度與寬度
  if (chatHistoryRef.value) {
    const el = chatHistoryRef.value;
    endOverlaySize.value.width = el.offsetWidth;
    endOverlaySize.value.height = getChatMaxHeightPx();
  }
  // 鎖定對話框高度
  lockChatBox.value = true;
  // 清空對話
  query.value = "";
  chatHistory.value = [];
  isFocused.value = false;
  preloadEndGif();
  nextTick(() => {
    isEndMode.value = true;
    // 進入結束模式後再次以最大容許值校正（避免清空後塌陷）
    endOverlaySize.value.height = getChatMaxHeightPx();
    startEndCountdown();
  });
}

onMounted(() => {
  // 進入頁面：保持靜態背景，重置時間戳
  gifTimestamp.value = Date.now();
  gifPreloaded.value = false;
  isFocused.value = false;

  // 監聽視窗大小變化,動態更新背景圖
  const handleResize = () => {
    windowWidth.value = window.innerWidth;
    if (isEndMode.value) {
      // 視窗改變時保持對話框最大容許高度
      endOverlaySize.value.height = getChatMaxHeightPx();
    }
  };
  window.addEventListener("resize", handleResize);

  // 組件卸載時移除監聽器
  onUnmounted(() => {
    window.removeEventListener("resize", handleResize);
  });

  // 可以在這裡加載歷史聊天記錄
  // chatHistory.value = ...
  // 移除自動 focus，讓使用者主動點擊才啟動動畫
  // if (inlineInput.value) {
  // 	inlineInput.value.focus()
  // }
});

onUnmounted(() => {
  if (countdownTimerId) {
    clearInterval(countdownTimerId);
    countdownTimerId = null;
  }
  lockChatBox.value = false;
  endOverlaySize.value = { width: 0, height: 0 };
});
</script>

<style scoped>
@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap");

.brand {
  font-family: "Inter", sans-serif;
  font-weight: 700; /* 或 800 看妳想多粗 */
  letter-spacing: -0.03em;
}

/* ===== Root & Reset ===== */
:root {
  --brand: #1e293b;
  --accent: #10b981;
  --line: #466bb4;
  --text: #0f172a;
  --muted: #334155;
}
* {
  box-sizing: border-box;
  min-width: 0;
}

html,
body {
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* ===== App Height Strategy ===== */
.app {
  display: flex;
  flex-direction: column;
  width: 100%;
  min-height: 100svh;
  min-width: 0;
  background: #efefef; /* 與 HomePage 相同的背景色 */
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

/* Header 按鈕區域 - 絕對定位在 logo 左邊 */
.header-actions {
  position: absolute;
  left: clamp(0.5rem, 2vw, 1rem);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.header-icon-btn {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  background: transparent;
  border: none;
  cursor: pointer;
  color: #334155;
  transition: background 0.15s;
}

.header-icon-btn:hover {
  background: #f1f5f9;
}

.header-icon-btn svg {
  width: 24px;
  height: 24px;
}

/* 左上角 LOGO - 保持原本位置 */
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

.main {
  flex: 1;
  display: grid;
  place-items: center;
  min-height: 100svh;
  height: 100%;
  overflow: hidden;
  width: 100%;
  margin-top: 70px;
  margin-bottom: 70px;
  background: #fdf5e4;
  background-position: center bottom;
  background-repeat: no-repeat;
  background-size: 100% 100%;
  background-image: url("@/assets/chatpage_bg.png");
}

.main.animated {
  background-image: url("@/assets/chatpage_bg_gif.gif");
  background-position: center bottom;
  background-repeat: no-repeat;
  background-size: 100% 100%;
}

/* 手機版和小螢幕使用 cp 版本的圖片 */
@media (max-width: 768px) {
  .main {
    background-image: url("@/assets/chatpage_bg_cp.png");
    background-size: 100% 100%;
    background-position: center bottom;
    background-repeat: no-repeat;
  }

  .main.animated {
    background-image: url("@/assets/chatpage_bg_cp_gif.gif");
    background-size: 100% 100%;
    background-position: center bottom;
    background-repeat: no-repeat;
  }
}

/* 平板尺寸 */
@media (min-width: 769px) and (max-width: 1024px) {
  .main {
    background-image: url("@/assets/chatpage_bg_cp.png");
    background-size: 100% 100%;
    background-position: center bottom;
    background-repeat: no-repeat;
  }

  .main.animated {
    background-image: url("@/assets/chatpage_bg_cp_gif.gif");
    background-size: 100% 100%;
    background-position: center bottom;
    background-repeat: no-repeat;
  }
}

@supports (height: 100dvh) {
  .app {
    min-height: 100dvh;
    height: 100dvh;
  }
  .main {
    min-height: calc(100dvh - 140px);
    height: calc(100dvh - 140px);
  }
}

/* ===== Center Panel ===== */
.center {
  width: clamp(320px, 92vw, 900px);
  padding-inline: clamp(12px, 4vw, 16px);
  display: flex;
  flex-direction: column;
  max-height: 100%;
  margin-inline: auto;
  padding-top: 2rem;
  transform: translateY(-5vh); /* 往上移動 5% 視窗高度 */
}
.brand {
  font-family: "Inter", sans-serif;
  font-weight: 700;
  letter-spacing: -0.03em;
  text-align: center;
  margin-bottom: 16px;
  font-size: clamp(28px, 6vw, 48px);
  color: var(--brand);
  user-select: none;
}

/* 歡迎訊息 */
.welcome-message {
  text-align: center;
  margin-bottom: clamp(0.5rem, 1.5vh, 1rem); /* ✅ 響應式間距 */
  margin-top: clamp(2rem, 6vh, 4rem); /* ✅ 響應式間距 */
  user-select: none;
  animation: fadeIn 0.8s ease-out;
  filter: grayscale(100%); /* 預設灰階 */
  transition: filter 4s ease-in-out; /* 更慢、更平滑的漸進過渡效果 */
}

/* 點擊輸入框後變彩色 */
.welcome-message.colorful {
  filter: grayscale(0%);
}

.welcome-greeting {
  font-family: "Inter", sans-serif;
  font-weight: 700;
  font-size: clamp(1.5rem, 3.5vw, 2.625rem); /* ✅ 24px~42px 流暢縮放 */
  color: #134972;
  margin-bottom: clamp(0.3rem, 1vh, 0.5rem); /* ✅ 響應式間距 */
  letter-spacing: -0.02em;
  line-height: 1.4;
}

.brand-name {
  font-weight: 800;
  font-size: 1.1em;
  letter-spacing: -0.01em;
}

/* Jobli 每個字母的顏色 */
.letter-j,
.letter-b,
.letter-i {
  color: #134972;
}

.letter-o,
.letter-l {
  color: #326e99;
}

.welcome-subtitle {
  font-family: "Inter", sans-serif;
  font-weight: 500;
  font-size: clamp(0.875rem, 2vw, 1.375rem); /* ✅ 14px~22px 流暢縮放 */
  color: #64748b;
  letter-spacing: 0.3px;
  line-height: 1.6;
  animation: fadeIn 1s ease-out 0.3s both;
}

/* 聊天記錄區域 */
.chat-history {
  width: 100%;
  flex: 1;
  margin-bottom: clamp(0.75rem, 2vh, 1.5rem); /* ✅ 響應式間距 */
  border-radius: clamp(12px, 3vw, 20px); /* ✅ 響應式圓角 */
  background: rgba(255, 255, 255, 0.95);
  margin-top: clamp(0.75rem, 2vh, 1.5rem); /* ✅ 響應式間距 */
  display: flex;
  flex-direction: column;
  max-height: calc((100vh - 260px) * 0.6663); /* 依畫面高度(扣除標題行、標語行、提示行、標尾欄)的66.63%比例 */
  min-height: clamp(150px, 30vh, 250px); /* ✅ 響應式最小高度 */
  overflow: hidden; /* 防止整個對話框溢出 */
}

/* 訊息容器 - 可滾動區域 */
.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: clamp(0.75rem, 2vw, 1.5rem); /* ✅ 響應式內距 */
  display: flex;
  flex-direction: column;
  gap: clamp(0.75rem, 2vh, 1.25rem); /* ✅ 響應式間距 */
  scrollbar-width: none; /* Firefox */
}

:global(.messages-container::-webkit-scrollbar) {
  display: none; /* Chrome, Edge, Safari */
  width: 0;
  height: 0;
}

/* 輸入動作區域 */
.input-actions {
  padding: clamp(8px, 1.5vw, 16px) clamp(12px, 2vw, 20px); /* ✅ 響應式內距 */
  border-top: 1px solid #e2e8f0;
  display: flex;
  justify-content: space-between;
  align-items: flex-end; /* 改為底部對齊 */
  gap: clamp(8px, 1.5vw, 16px); /* ✅ 響應式間距 */
  background: #ffffff;
  flex-shrink: 0;
  min-height: clamp(60px, 10vh, 80px); /* ✅ 響應式最小高度 */
}

.inline-input {
  flex: 1;
  min-height: clamp(20px, 3vh, 28px); /* ✅ 響應式最小高度 */
  max-height: clamp(120px, 20vh, 200px); /* ✅ 響應式最大高度 */
  border: none;
  outline: none;
  font-size: clamp(0.875rem, 1.5vw, 1rem); /* ✅ 14px~16px 響應式字型 */
  padding: clamp(6px, 1vw, 10px) clamp(10px, 1.5vw, 14px); /* ✅ 響應式內距 */
  background: transparent;
  color: var(--text);
  overflow-y: auto; /* 超過最大高度時出現捲軸 */
  font-family: inherit;
  line-height: 1.5;
  word-wrap: break-word;
  white-space: pre-wrap;
  border-radius: clamp(6px, 1vw, 10px); /* ✅ 響應式圓角 */
  transition: background 0.2s;
  scrollbar-width: none; /* Firefox 隱藏捲軸 */
}

.inline-input::-webkit-scrollbar {
  display: none; /* Chrome, Safari, Edge 隱藏捲軸 */
}

.inline-input:focus {
  background: #f8fafc;
}

.inline-input:empty:before {
  content: attr(data-placeholder);
  color: #94a6b8;
  font-style: italic;
}

.analyze-btn {
  display: flex;
  align-items: center;
  gap: clamp(4px, 0.8vw, 8px); /* ✅ 響應式間距 */
  padding: clamp(8px, 1.2vw, 12px) clamp(16px, 2.5vw, 24px); /* ✅ 響應式內距 */
  border-radius: clamp(8px, 1.5vw, 14px); /* ✅ 響應式圓角 */
  background: #10b981;
  border: none;
  cursor: pointer;
  color: white;
  font-weight: 600;
  font-size: clamp(0.875rem, 1.5vw, 0.9375rem); /* ✅ 14px~15px 響應式字型 */
  transition: all 0.3s ease;
}

.analyze-btn:hover:not(:disabled) {
  background: #059669;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.analyze-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.analyze-btn svg {
  width: 18px;
  height: 18px;
}

/* 提示按鈕樣式 */
.hint-btn {
  display: flex;
  align-items: center;
  gap: clamp(4px, 0.8vw, 8px); /* ✅ 響應式間距 */
  padding: clamp(8px, 1.2vw, 12px) clamp(16px, 2.5vw, 24px); /* ✅ 響應式內距 */
  border-radius: clamp(8px, 1.5vw, 14px); /* ✅ 響應式圓角 */
  background: #e0e7ff;
  border: none;
  cursor: not-allowed;
  color: #4f46e5;
  font-weight: 600;
  font-size: clamp(0.8125rem, 1.4vw, 0.875rem); /* ✅ 13px~14px 響應式字型 */
  transition: all 0.3s ease;
  opacity: 0.8;
}

.hint-btn svg {
  width: 18px;
  height: 18px;
}

/* 工作推薦按鈕 */
.job-recommend-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  border-radius: 12px;
  border: none;
  cursor: pointer;
  font-weight: 600;
  font-size: 15px;
  transition: all 0.3s ease;
}

.job-recommend-btn svg {
  width: 18px;
  height: 18px;
}

.need-btn {
  background: linear-gradient(135deg, #134972 0%, #326e99 100%);
  color: white;
}

.need-btn:hover {
  background: linear-gradient(135deg, #0d3551 0%, #275678 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(19, 73, 114, 0.3);
}

.no-need-btn {
  background: #f3f4f6;
  color: #6b7280;
}

.no-need-btn:hover {
  background: #e5e7eb;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.send-btn {
  display: flex;
  align-items: center;
  gap: clamp(4px, 0.8vw, 8px); /* ✅ 響應式間距 */
  padding: clamp(8px, 1.2vw, 12px) clamp(16px, 2.5vw, 24px); /* ✅ 響應式內距 */
  border-radius: clamp(8px, 1.5vw, 14px); /* ✅ 響應式圓角 */
  background: linear-gradient(135deg, #ff914d 0%, #ffb84d 50%, #ffd54d 100%);
  border: none;
  cursor: pointer;
  color: white;
  font-weight: 600;
  font-size: clamp(0.875rem, 1.5vw, 0.9375rem); /* ✅ 14px~15px 響應式字型 */
  transition: all 0.3s ease;
}

.send-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #ff7a26 0%, #ffa726 50%, #ffc426 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(255, 145, 77, 0.3);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.send-btn svg {
  width: 18px;
  height: 18px;
}

.message {
  display: flex;
  flex-direction: column;
  gap: clamp(0.4rem, 1vh, 0.6rem); /* ✅ 響應式間距 */
  max-width: 85%;
  padding: clamp(0.75rem, 2vw, 1.25rem); /* ✅ 響應式內距 */
  border-radius: clamp(12px, 2vw, 18px); /* ✅ 響應式圓角 */
  animation: fadeIn 0.3s ease-out;
  position: relative;
  font-size: clamp(0.875rem, 1.5vw, 1rem); /* ✅ 14px~16px 響應式字型 */
  line-height: 1.6; /* ✅ 增加行距 */
}

.message-header {
  position: absolute;
  top: 8px;
  right: 8px;
  display: flex;
  gap: 4px;
  opacity: 0;
  transition: opacity 0.2s;
}

.message:hover .message-header {
  opacity: 1;
}

.edit-btn {
  width: 28px;
  height: 28px;
  padding: 4px;
  border: none;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.edit-btn:hover {
  background: rgba(255, 255, 255, 1);
  transform: scale(1.1);
}

.edit-btn svg {
  width: 16px;
  height: 16px;
  stroke: #64748b;
}

.message-edit-wrapper {
  display: flex;
  flex-direction: column;
  gap: 8px;
  width: 100%;
}

.message-edit-input {
  width: 100%;
  min-height: auto;
  max-height: none; /* 移除最大高度限制 */
  padding: 0;
  border: none;
  background: transparent;
  font-size: 16px;
  font-family: inherit;
  font-weight: 600;
  letter-spacing: 0.4px;
  line-height: 1.8;
  color: #ffffff;
  resize: none;
  outline: none;
  overflow: hidden; /* 隱藏捲軸 */
}

.message-edit-input::placeholder {
  color: rgba(255, 255, 255, 0.7);
}

.message-edit-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  margin-top: 8px;
}

.save-edit-btn,
.cancel-edit-btn {
  padding: 4px 12px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.save-edit-btn {
  background: rgba(255, 255, 255, 0.9);
  color: #ddbb73;
}

.save-edit-btn:hover {
  background: rgba(255, 255, 255, 1);
}

.cancel-edit-btn {
  background: rgba(255, 255, 255, 0.2);
  color: #ffffff;
}

.cancel-edit-btn:hover {
  background: rgba(255, 255, 255, 0.3);
}

.message.user {
  align-self: flex-end;
  background: linear-gradient(135deg, #e5c687 0%, #ddbb73 100%);
  color: #ffffff;
  font-weight: 600;
  letter-spacing: 0.4px; /* ← 微調字距 */
  line-height: 1.8; /* ← 增加行距 */
  padding: clamp(14px, 2.5vw, 22px) clamp(16px, 3vw, 26px); /* ✅ 響應式內距 */
  border-radius: clamp(12px, 2vw, 18px); /* ✅ 響應式圓角 */
  text-shadow: 0 2px 5px rgba(0, 0, 0, 0.12);
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.15),
    inset 0 0 1px rgba(255, 255, 255, 0.3);
  max-width: 75%; /* ← 避免一行太長，視覺負擔減輕 */
  width: fit-content;
  font-size: clamp(0.9rem, 1.6vw, 1.05rem); /* ✅ 14.4px~16.8px 響應式字型 */
}

.message.user:has(.message-edit-wrapper) {
  width: 100%;
  max-width: 75%;
  min-width: 200px; /* 編輯時才設定最小寬度 */
}

.message.assistant {
  align-self: flex-start;
  background: transparent;
  color: #0f172a;
  padding: 0.5rem 0;
  max-width: 100%; /* 讓包含表格的訊息能夠佔滿寬度 */
}

/* 當 assistant 訊息包含表格時，強制佔滿寬度 */
.message.assistant:has(.job-results) {
  max-width: 100%;
  width: 100%;
}

.message.scroll-hint {
  align-self: center;
  background: transparent;
  color: #9e9e9e;
  font-size: 0.9rem;
  padding: 0.2rem 0;
  margin-top: 1.5rem; /* 與上方對話框增加間距 */
  margin-bottom: -0.5rem;
  text-align: center;
  max-width: 100%;
  width: 100%;
  animation: fadeIn 0.5s ease-out;
}

.message-content {
  line-height: 1.5;
  word-break: break-word;
}

.message-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.reference-link {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.2);
  color: currentColor;
  text-decoration: none;
  font-size: 0.875rem;
  transition: all 0.2s;
}

.reference-link:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-1px);
}

/* Loading 動畫 */
.loading-indicator {
  align-self: flex-start;
  padding: 1rem;
  background: #f2f3f3;
  border-radius: 16px;
}

.typing-dots {
  display: flex;
  gap: 0.25rem;
}

.typing-dots span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #94a4b8;
  animation: typing 1s infinite;
}

.typing-dots span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-dots span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-4px);
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.row {
  display: flex;
  align-items: center;
  width: 100%;
  gap: 8px;
}

.query {
  flex: 1;
  min-height: 44px;
  max-height: 150px;
  border: none;
  outline: none;
  font-size: 16px;
  padding: 12px 16px;
  background: #ffffff;
  color: var(--text);
  width: 100%;
  resize: vertical;
  overflow-y: auto;
  font-family: inherit;
  line-height: 1.5;
  border-radius: 8px;
}

.query::placeholder {
  color: #94a3b8;
}

/* ===== Search Card ===== */
.search-card {
  border-top: 1px solid #e2e8f0;
  border-radius: 0 0 20px 20px;
  padding: 12px 16px;
  max-width: 100%;
  width: 100%;
  background-color: #ffffff;
  flex-shrink: 0; /* 防止被壓縮 */
}
.search-card.focus {
  box-shadow: inset 0 0 0 2px rgba(16, 185, 129, 0.2);
}

.submit-btn {
  width: 44px;
  height: 44px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: 12px;
  background: linear-gradient(135deg, #ff914d 0%, #ffb84d 50%, #ffd54d 100%);
  border: none;
  cursor: pointer;
  color: white;
  transition: all 0.3s ease;
}

.submit-btn:hover {
  background: linear-gradient(135deg, #ff7a26 0%, #ffa726 50%, #ffc426 100%);
  transform: scale(1.05);
}

.submit-btn svg {
  width: 22px;
  height: 22px;
}

.hint {
  text-align: center;
  color: #94a3b8;
  margin-top: clamp(8px, 1.5vh, 16px); /* ✅ 響應式間距 */
  font-size: clamp(0.75rem, 1.3vw, 0.8125rem); /* ✅ 12px~13px 響應式字型 */
  line-height: 1.5; /* ✅ 增加行距 */
}

/* Toast */
.toast {
  position: fixed;
  left: 50%;
  bottom: 24px;
  transform: translateX(-50%);
  background: #0f172a;
  color: #fff;
  padding: 8px 14px;
  border-radius: 999px;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
  font-size: 13px;
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* ===== RWD ===== */

/* ✅ 大螢幕時 logo 稍微往右移 */
@media (min-width: 1025px) {
  .header-wrapper {
    padding-left: clamp(2rem, 8vw, 8rem);
    padding-right: clamp(2rem, 8vw, 8rem);
  }

  .top-left-logo {
    margin-left: 1rem; /* ✅ logo 往右移一點點 */
  }

  /* 滿版時縮短對話框高度 */
  .chat-history {
    max-height: calc((100vh - 260px) * 0.6663); /* 依畫面高度(扣除標題行、標語行、提示行、標尾欄)的66.63%比例 */
  }

  /* 滿版時增加對話框寬度 */
  .center {
    width: clamp(500px, 75vw, 1200px); /* ✅ 調整寬度範圍 */
  }

  /* ✅ 桌面版字型調整 */
  .welcome-greeting {
    font-size: clamp(1.75rem, 3vw, 2.5rem); /* ✅ 28px~40px */
  }

  .welcome-subtitle {
    font-size: clamp(1rem, 1.8vw, 1.25rem); /* ✅ 16px~20px */
  }

  .message {
    font-size: clamp(0.9375rem, 1.2vw, 1.0625rem); /* ✅ 15px~17px */
  }
}

/* ✅ 24吋螢幕優化 (1920x1080) - 保持與原本相同比例 */
@media (min-width: 1025px) and (max-width: 1920px) {
  .center {
    width: clamp(600px, 55vw, 1100px); /* ✅ 使用視窗寬度的固定比例 */
  }

  .chat-history {
    max-height: calc((100vh - 260px) * 0.6663); /* 依畫面高度(扣除標題行、標語行、提示行、標尾欄)的66.63%比例 */
  }

  .welcome-greeting {
    font-size: clamp(1.75rem, 2.8vw, 2.2rem); /* ✅ 28px~35px */
  }

  .welcome-subtitle {
    font-size: clamp(1rem, 1.5vw, 1.1rem); /* ✅ 16px~17.6px */
  }

  /* ✅ 24吋螢幕訊息字型調整 */
  .message {
    font-size: clamp(0.875rem, 0.95vw, 1rem); /* ✅ 14px~16px，更細緻的縮放 */
  }

  .message.user {
    font-size: clamp(0.9rem, 1vw, 1.05rem); /* ✅ 14.4px~16.8px */
  }

  .message.assistant {
    font-size: clamp(0.875rem, 0.95vw, 1rem); /* ✅ 14px~16px */
  }
}

/* ✅ 27吋以上大螢幕 (2560px+) */
@media (min-width: 1921px) {
  .center {
    width: clamp(800px, 50vw, 1400px); /* ✅ 大螢幕使用更寬的對話框 */
  }

  .chat-history {
    max-height: calc((100vh - 260px) * 0.6663); /* 依畫面高度(扣除標題行、標語行、提示行、標尾欄)的66.63%比例 */
  }

  /* ✅ 27吋螢幕訊息字型調整 */
  .message {
    font-size: clamp(
      0.9375rem,
      0.75vw,
      1.0625rem
    ); /* ✅ 15px~17px，大螢幕更精細 */
  }

  .message.user {
    font-size: clamp(0.9375rem, 0.8vw, 1.125rem); /* ✅ 15px~18px */
  }

  .message.assistant {
    font-size: clamp(0.9375rem, 0.75vw, 1.0625rem); /* ✅ 15px~17px */
  }
}

/* ✅ 中小螢幕時 logo 置中 */
@media (max-width: 1024px) {
  .header-wrapper {
    justify-content: center;
  }

  .header-actions {
    left: 0.5rem;
  }

  .top-left-logo {
    position: static;
    transform: none;
    width: auto;
    text-align: center;
  }

  .query {
    height: 52px;
  }
}

@media (max-width: 768px) {
  .header-wrapper {
    padding-top: 0.5rem;
    padding-left: 1rem;
    padding-right: 1rem;
  }

  .header-actions {
    left: 0.25rem;
    gap: 0.25rem;
  }

  .header-icon-btn {
    width: 36px;
    height: 36px;
  }

  .header-icon-btn svg {
    width: 20px;
    height: 20px;
  }

  .top-left-logo {
    position: relative;
    top: clamp(1rem, 4vh, 1.7rem);
    margin-bottom: clamp(2rem, 6vh, 3rem);
  }

  .top-left-logo img {
    height: clamp(40px, 8vw, 50px);
  }

  .center {
    width: clamp(300px, 96vw, 720px); /* ✅ 手機版增加寬度 */
    padding-inline: clamp(6px, 1.5vw, 12px); /* ✅ 減少左右邊距 */
  }

  .brand {
    font-size: clamp(1.5rem, 6vw, 2.25rem); /* ✅ 24px~36px 響應式 */
    margin-bottom: clamp(8px, 2vh, 16px); /* ✅ 響應式間距 */
  }

  .welcome-greeting {
    font-size: clamp(1.25rem, 5vw, 1.875rem); /* ✅ 20px~30px 手機版 */
  }

  .welcome-subtitle {
    font-size: clamp(0.8125rem, 3.5vw, 1rem); /* ✅ 13px~16px 手機版 */
  }

  .chat-history {
    max-height: calc(100vh - 450px); /* ✅ 手機版調整高度 */
    border-radius: 16px; /* ✅ 手機版使用固定圓角 */
  }

  .search-card {
    padding: 6px;
    border-radius: 16px;
  }

  .query {
    height: 48px;
    font-size: 15px;
    padding: 0 16px;
  }

  .submit-btn {
    width: 40px;
    height: 40px;
  }

  .submit-btn svg {
    width: 20px;
    height: 20px;
  }

  /* ✅ 手機版按鈕調整 */
  .analyze-btn,
  .send-btn,
  .hint-btn {
    font-size: clamp(0.8125rem, 3.5vw, 0.875rem); /* ✅ 13px~14px */
    padding: 8px 16px; /* ✅ 固定內距 */
  }

  /* ✅ 手機版訊息框調整 */
  .message {
    max-width: 90%; /* ✅ 手機版增加寬度 */
    font-size: clamp(0.8125rem, 3.8vw, 0.9375rem); /* ✅ 13px~15px */
  }

  .message.user {
    font-size: clamp(0.875rem, 4vw, 1rem); /* ✅ 14px~16px */
    padding: 12px 16px; /* ✅ 固定內距 */
  }
}

:global(html),
:global(body) {
  height: 100%;
  overflow: hidden;
  scrollbar-gutter: stable;
}

.main {
  overflow-y: auto;
  height: 100%;
  scrollbar-width: none;
  -ms-overflow-style: none;
}
:global(.main::-webkit-scrollbar) {
  display: none;
  width: 0;
  height: 0;
}

/* Job Results Table Styles */
.job-results {
  width: 100%;
  overflow-x: auto;
  margin: 1rem 0 0 0;
  padding: 0;
}

.job-table {
  width: 100%;
  table-layout: fixed; /* 固定表格佈局，確保欄位寬度按比例分配 */
  border-collapse: collapse;
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.job-table th,
.job-table td {
  padding: clamp(20px, 3vh, 24px) clamp(8px, 1.2vw, 12px);
  text-align: left;
  word-wrap: break-word;
  overflow-wrap: break-word;
  vertical-align: middle;
  line-height: 1.6;
  border-bottom: 1px solid #e5e7eb;
}

.job-table thead tr th {
  background: #f8fafc;
  font-weight: 600;
  color: #334155;
  white-space: nowrap;
  font-size: clamp(0.8125rem, 1.8vw, 0.95rem);
}

.job-table tbody tr:last-child td {
  border-bottom: none;
}

.job-table tbody tr:hover td {
  background: #f8fafc;
}

/* 職缺列間隔樣式 */
.job-table tbody tr.spacer-top,
.job-table tbody tr.spacer-bottom {
  height: 5px;
  line-height: 5px;
}

.job-table tbody tr.spacer-top td,
.job-table tbody tr.spacer-bottom td {
  padding: 0 !important;
  height: 5px;
  border-bottom: none !important;
  background: transparent !important;
}

.job-table tbody tr.separator-line {
  height: 3px;
  line-height: 3px;
}

.job-table tbody tr.separator-line td {
  padding: 0 !important;
  height: 3px;
  border-bottom: none !important;
  background: #000 !important;
}

.job-table tbody tr.spacer-top:hover td,
.job-table tbody tr.spacer-bottom:hover td,
.job-table tbody tr.separator-line:hover td {
  background: transparent !important;
}

.job-table tbody tr.separator-line:hover td {
  background: #000 !important;
}

/* 手機版調整表格字型和內距 */
@media (max-width: 768px) {
  .job-table th,
  .job-table td {
    padding: clamp(18px, 3vh, 24px) clamp(4px, 1vw, 8px); /* 增加手機版上下內距 */
    font-size: clamp(0.75rem, 3vw, 0.875rem); /* 手機版更小的字型 */
    min-height: clamp(50px, 8vh, 80px); /* 手機版最小列高 */
  }

  .job-table th {
    font-size: clamp(0.75rem, 3vw, 0.8125rem);
    padding: clamp(16px, 2.8vh, 20px) clamp(4px, 1vw, 8px);
  }

  /* 手機版操作欄 */
  .job-table td:last-child {
    padding: clamp(18px, 3vh, 24px) clamp(4px, 1vw, 6px);
  }

  .job-table td:last-child .job-actions {
    min-height: clamp(70px, 10vh, 100px); /* 手機版兩個按鈕的最小高度 */
  }
}

.job-actions {
  display: flex;
  flex-direction: column;
  align-items: center; /* 按鈕左右置中 */
  gap: clamp(10px, 1.8vh, 14px); /* 增加按鈕間距 */
  justify-content: center; /* 垂直置中 */
  width: 100%; /* 確保容器佔滿寬度 */
}

.send-resume-btn,
.view-details-btn {
  padding: clamp(6px, 1.2vh, 9px) clamp(14px, 2vw, 20px); /* 減少垂直內距，增加水平內距 */
  border-radius: 10px;
  font-size: clamp(0.75rem, 2vw, 0.875rem); /* 響應式字型 */
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  width: 90%; /* 按鈕寬度設為 90%，左右留白 */
  max-width: 180px; /* 最大寬度限制 */
  line-height: 1.3; /* 按鈕文字行高 */
  text-align: center;
  white-space: nowrap; /* 防止文字換行 */
}

/* 手機版按鈕調整 */
@media (max-width: 768px) {
  .send-resume-btn,
  .view-details-btn {
    padding: clamp(5px, 1vh, 8px) clamp(10px, 2vw, 14px);
    font-size: clamp(0.6875rem, 3vw, 0.75rem); /* 手機版更小字型 */
    width: 95%; /* 手機版按鈕寬度 */
    max-width: 160px; /* 手機版最大寬度 */
  }

  .job-actions {
    gap: clamp(8px, 1.5vh, 12px); /* 增加手機版按鈕間距 */
  }
}

.view-details-btn {
  background: white;
  color: #134972;
  border: 2px solid #134972;
}

.view-details-btn:hover {
  background: #f0f7ff;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(19, 73, 114, 0.15);
}

.send-resume-btn {
  background: #134972;
  color: white;
  border: 2px solid #134972;
}

.send-resume-btn:hover {
  background: #0d3551;
  border-color: #0d3551;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(19, 73, 114, 0.3);
}

/* 表格欄寬與列高優化 */
.job-table td {
  vertical-align: middle;
  min-height: clamp(60px, 10vh, 100px); /* 響應式最小列高 */
}

/* 操作欄特別處理：確保兩個按鈕有足夠空間，並左右置中 */
.job-table td:last-child {
  vertical-align: middle;
  padding: clamp(22px, 3.5vh, 30px) clamp(8px, 1.2vw, 12px); /* 操作欄更多上下內距 */
  text-align: center; /* 操作欄內容左右置中 */
}

.job-table td:last-child .job-actions {
  min-height: clamp(80px, 12vh, 120px); /* 兩顆直式按鈕的最小高度（響應式）*/
}

/* 結束並離開按鈕（行內樣式） */
.end-leave-btn-inline {
  background: transparent;
  color: #134972;
  border: 2px solid #134972;
  padding: 6px 12px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.2s;
  margin-left: 8px;
  vertical-align: middle;
}
.end-leave-btn-inline:hover {
  background: #134972;
  color: white;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(19, 73, 114, 0.2);
}

/* 結束模式：chat-history 套用 HomePage 背景 */
.chat-history.end-mode-active {
  background-image: none;
  background-size: initial;
  background-position: initial;
  background-repeat: no-repeat;
  position: relative;
  container-type: inline-size;
}

/* 結束覆層內文樣式（對齊 HomePage 左側資訊風格） */
.end-panel-wrapper {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  z-index: 10;
}

.end-panel {
  flex: 1;
  display: flex;
  justify-content: flex-start;
  align-items: flex-start;
  padding: clamp(2rem, 6vw, 4rem) clamp(1.5rem, 4vw, 3rem);
  background: transparent;
}

.end-bottom {
  position: relative;
  text-align: center;
  padding: 16px 12px;
  width: 100%;
  background: transparent;
}

.end-left {
  max-width: min(90%, 900px);
}
.end-title {
  margin: 0;
  margin-top: clamp(40px, 12%, 120px);
  color: #164b76;
  font-weight: 850;
  font-size: clamp(1.5rem, 4.5cqw, 3rem);
  line-height: 1.2;
  letter-spacing: clamp(0.5px, 0.3cqw, 4px);
  font-family: "Noto Sans TC", "Noto Sans", sans-serif;
}
.end-subtitle {
  margin-top: 0;
  color: #475569;
  font-size: clamp(0.875rem, 2.5cqw, 1.125rem);
  line-height: 1.6;
  text-align: center;
}

/* 手機版 end-mode 背景 */
@media (max-width: 768px) {
  .chat-history.end-mode-active {
    background-image: none;
  }
  .end-title {
    margin-top: clamp(20px, 8%, 60px);
    font-size: clamp(1.25rem, 5.5cqw, 2rem);
  }
  .end-subtitle {
    font-size: clamp(0.8rem, 3cqw, 1rem);
  }
}

/* 平板版 end-mode 背景 */
@media (min-width: 769px) and (max-width: 1024px) {
  .chat-history.end-mode-active {
    background-image: none;
  }
}

/* ===== 履歷投遞彈窗樣式 ===== */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  padding: 1rem;
  backdrop-filter: blur(4px);
}

.modal-container {
  background: white;
  border-radius: 16px;
  max-width: 600px;
  width: 100%;
  max-height: 85vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: modalSlideIn 0.3s ease-out;
}

.modal-body {
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  overflow-y: auto;
  flex: 1 1 auto;
  min-height: 0;
  scrollbar-width: none;
  -ms-overflow-style: none;
}

.modal-body::-webkit-scrollbar {
  display: none;
}

@keyframes modalSlideIn {
  from {
    transform: translateY(-20px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.modal-header {
  position: relative;
  padding: 1.5rem;
  border-bottom: 1px solid #e5e7eb;
  background: linear-gradient(135deg, #134972 0%, #326e99 100%);
  color: white;
  border-radius: 16px 16px 0 0;
  min-height: 80px;
}

.modal-header-content {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding-right: 3rem;
}

.modal-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0;
  color: white;
}

.modal-subtitle {
  font-size: 0.95rem;
  opacity: 0.9;
  margin: 0;
  color: #e5e7eb;
}

.modal-close-btn {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  transition: all 0.2s;
  z-index: 10;
}

.modal-close-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: scale(1.1);
}

.modal-close-btn svg {
  width: 20px;
  height: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 600;
  color: #334155;
  font-size: 0.95rem;
}

.form-input,
.form-select,
.form-textarea {
  padding: 0.75rem;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 0.95rem;
  transition: all 0.2s;
  font-family: inherit;
}

.form-input:focus,
.form-select:focus,
.form-textarea:focus {
  outline: none;
  border-color: #134972;
  box-shadow: 0 0 0 3px rgba(19, 73, 114, 0.1);
}

.form-textarea {
  resize: vertical;
  min-height: 120px;
  line-height: 1.6;
}

.file-upload-wrapper {
  position: relative;
}

.file-input {
  position: absolute;
  width: 0.1px;
  height: 0.1px;
  opacity: 0;
  overflow: hidden;
  z-index: -1;
}

.file-upload-label {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  border: 2px dashed #cbd5e1;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  background: #f8fafc;
  color: #64748b;
  font-weight: 500;
}

.file-upload-label:hover {
  border-color: #134972;
  background: #f1f5f9;
  color: #134972;
}

.file-upload-label svg {
  width: 24px;
  height: 24px;
  flex-shrink: 0;
}

.file-name {
  color: #134972;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ai-chat-section {
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  padding: 1rem;
  border-radius: 12px;
  border: 1px solid #bae6fd;
}

.ai-input-wrapper {
  display: flex;
  gap: 0.75rem;
}

.ai-input {
  flex: 1;
}

.ai-generate-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.25rem;
  background: linear-gradient(135deg, #134972 0%, #326e99 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
}

.ai-generate-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #0d3551 0%, #275678 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(19, 73, 114, 0.3);
}

.ai-generate-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.ai-generate-btn svg {
  width: 18px;
  height: 18px;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.form-hint {
  font-size: 0.8125rem;
  color: #6b7280;
  margin-top: 0.25rem;
  display: block;
}

.job-info-display {
  background: #f9fafb;
  padding: 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid #e5e7eb;
}

.job-info-display p {
  margin: 0.25rem 0;
  font-size: 0.9375rem;
  color: #374151;
}

.modal-footer {
  padding: 1rem 1.5rem;
  border-top: 1px solid #e5e7eb;
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
  background: #f8fafc;
  border-radius: 0 0 16px 16px;
  flex-shrink: 0;
}

/* 統一彈窗底部兩顆按鈕的寬度與置中 */
.modal-footer .modal-btn {
  min-width: 140px;
  justify-content: center;
}

.modal-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 0.95rem;
}

.cancel-btn {
  background: #e5e7eb;
  color: #475569;
}

.cancel-btn:hover {
  background: #cbd5e1;
}

.submit-btn {
  background: linear-gradient(135deg, #ff914d 0%, #ffb84d 50%, #ffd54d 100%);
  color: white;
  white-space: nowrap;
}

.submit-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #ff7a26 0%, #ffa726 50%, #ffc426 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(255, 145, 77, 0.3);
}

.submit-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.submit-btn svg {
  width: 18px;
  height: 18px;
}

/* 手機版樣式調整 */
@media (max-width: 768px) {
  .modal-container {
    max-width: 100%;
    margin: 0.5rem;
    max-height: 90vh;
  }

  .modal-header {
    padding: 1rem;
  }

  .modal-title {
    font-size: 1.25rem;
  }

  .modal-body {
    padding: 1rem;
  }

  .ai-input-wrapper {
    flex-direction: column;
  }

  .ai-generate-btn {
    width: 100%;
    justify-content: center;
  }

  .modal-footer {
    flex-direction: column;
    gap: 0.5rem;
  }

  .modal-btn {
    width: 100%;
    justify-content: center;
  }
}
</style>
