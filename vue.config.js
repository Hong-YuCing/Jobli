const { defineConfig } = require('@vue/cli-service')

// 開發時將 /api/* 轉發到本地聊天伺服器（chat_server.py，預設 5000）
// chat_server 會再呼叫 AI 分析服務 (app.py，預設 5001)
module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    proxy: {
      '^/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false,
        pathRewrite: { '^/api': '' }
      }
    }
  }
})
