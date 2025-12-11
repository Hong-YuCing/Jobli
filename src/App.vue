<template>
  <div>
    <HomePage v-if="page === 'home'" @goChat="page = 'chat'" :key="homeKey" />
    <ChatPage v-else @goBack="handleGoBack" />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import HomePage from './components/HomePage.vue'
import ChatPage from './components/ChatPage.vue'

const page = ref('home')
const homeKey = ref(0)

const handleGoBack = () => {
  // increment key to force HomePage remount (so its mounted hook can reload background)
  homeKey.value++
  page.value = 'home'
}
</script>
