<template>
  <div class="chat-container">
    <h2>我的专属 AI 助手</h2>
    
    <!-- 聊天记录显示区 -->
    <div class="chat-box">
      <div v-for="(msg, index) in messages" :key="index" :class="['message', msg.role]">
        <!-- 显示发送者名字 -->
        <b>{{ msg.role === 'user' ? '你：' : 'AI：' }}</b>
        <!-- 显示具体内容 -->
        <span>{{ msg.content }}</span>
      </div>
    </div>

    <!-- 底部输入区 -->
    <div class="input-area">
      <input 
        v-model="userInput" 
        @keyup.enter="sendMessage" 
        placeholder="输入你想说的话，按回车发送..." 
      />
      <button @click="sendMessage">发送</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const userInput = ref('')
// 存储聊天记录的数组
const messages = ref([])

const sendMessage = async () => {
  const text = userInput.value.trim()
  if (!text) return

  // 1. 把用户的话加到聊天记录里
  messages.value.push({ role: 'user', content: text })
  
  // 2. 清空输入框
  userInput.value = ''

  // 3. 提前给 AI 占个座，准备接收流式回复
  const aiMessageIndex = messages.value.length
  messages.value.push({ role: 'ai', content: '' })

  try {
    // 4. 使用 fetch 去请求我们的 FastAPI 后端
    const response = await fetch(`http://127.0.0.1:8000/chat?prompt=${encodeURIComponent(text)}`)
    
    // 5. 获取读取流的 reader
    const reader = response.body.getReader()
    const decoder = new TextDecoder('utf-8')

    // 6. 循环读取数据块
    while (true) {
      const { done, value } = await reader.read()
      if (done) break // 读完了就退出

      // 把二进制数据转成文本
      const chunk = decoder.decode(value, { stream: true })
      
      // 后端传过来的格式是 "data: {...}\n\n"
      const lines = chunk.split('\n')
      for (const line of lines) {
        if (line.startsWith('data:')) {
          const dataStr = line.substring(5).trim()
          if (dataStr === '[DONE]') continue
          
          try {
            // 解析 JSON，提取 AI 回复的文本片段
            const parsed = JSON.parse(dataStr)
            const token = parsed.choices[0].delta.content || ''
            
            // 把新的字拼接上去，Vue 会自动更新页面
            messages.value[aiMessageIndex].content += token
          } catch (e) {
            // 有时候数据没传完整，解析会报错，忽略即可
          }
        }
      }
    }
  } catch (error) {
    console.error('请求失败:', error)
    messages.value[aiMessageIndex].content = '抱歉，AI 似乎断网了。'
  }
}
</script>

<style>
/* 这里是一些简单的 CSS 样式，让界面好看点 */
.chat-container {
  max-width: 600px;
  margin: 40px auto;
  font-family: sans-serif;
}
.chat-box {
  border: 1px solid #ccc;
  border-radius: 8px;
  height: 400px;
  padding: 16px;
  overflow-y: auto;
  margin-bottom: 16px;
  background-color: #f9f9f9;
}
.message {
  margin-bottom: 12px;
  line-height: 1.5;
}
.message.user {
  text-align: right;
  color: #007bff;
}
.message.ai {
  text-align: left;
  color: #333;
}
.input-area {
  display: flex;
  gap: 10px;
}
.input-area input {
  flex: 1;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 4px;
}
.input-area button {
  padding: 10px 20px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
</style>