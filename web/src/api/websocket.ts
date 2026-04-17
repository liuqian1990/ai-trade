export class WSClient {
  private ws: WebSocket | null = null
  private url: string
  onMessage: ((data: any) => void) | null = null
  onOpen: (() => void) | null = null
  onClose: (() => void) | null = null

  constructor() {
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
    this.url = `${protocol}//${location.host}/api/ws/live`
  }

  connect() {
    this.ws = new WebSocket(this.url)
    this.ws.onopen = () => {
      this.onOpen?.()
    }
    this.ws.onclose = () => {
      this.onClose?.()
    }
    this.ws.onmessage = (e) => {
      try {
        this.onMessage?.(JSON.parse(e.data))
      } catch {
        // ignore parse errors
      }
    }
  }

  send(data: object) {
    this.ws?.send(JSON.stringify(data))
  }

  disconnect() {
    this.ws?.close()
    this.ws = null
  }

  get isConnected() {
    return this.ws?.readyState === WebSocket.OPEN
  }
}
