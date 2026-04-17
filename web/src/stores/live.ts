import { defineStore } from 'pinia'
import { ref, reactive } from 'vue'
import { WSClient } from '@/api/websocket'
import type { ChanAnalysis } from '@/types/chan'

export const useLiveStore = defineStore('live', () => {
  const wsClient = ref<WSClient | null>(null)
  const connected = ref(false)
  const ticks = ref<any[]>([])
  const analysis = ref<ChanAnalysis | null>(null)
  const indicators = reactive<Record<string, any>>({})

  function connect() {
    if (wsClient.value?.isConnected) return

    const client = new WSClient()

    client.onOpen = () => {
      connected.value = true
    }

    client.onClose = () => {
      connected.value = false
    }

    client.onMessage = (data: any) => {
      if (data.type === 'tick') {
        ticks.value.push(data)
        if (ticks.value.length > 500) {
          ticks.value = ticks.value.slice(-500)
        }
      } else if (data.type === 'analysis') {
        analysis.value = data.payload
      } else if (data.type === 'indicators') {
        Object.assign(indicators, data.payload)
      }
    }

    client.connect()
    wsClient.value = client
  }

  function disconnect() {
    wsClient.value?.disconnect()
    wsClient.value = null
    connected.value = false
  }

  return {
    wsClient,
    connected,
    ticks,
    analysis,
    indicators,
    connect,
    disconnect,
  }
})
