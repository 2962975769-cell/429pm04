const app = getApp()

Page({
  data: {
    history: [],
    isLoading: false,
    page: 1,
    pageSize: 20,
    hasMore: true
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadHistory()
  },

  initPage() {
    this.setData({
      page: 1,
      hasMore: true,
      history: []
    })
    this.loadHistory()
  },

  loadHistory() {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    app.request({
      url: '/user/history',
      data: {
        page: this.data.page,
        per_page: this.data.pageSize
      }
    }).then(res => {
      let history = that.data.page === 1 
        ? res.history 
        : [...that.data.history, ...res.history]
      
      that.setData({
        history: history,
        isLoading: false,
        hasMore: res.history && res.history.length >= that.data.pageSize
      })
    }).catch(err => {
      console.error('加载历史记录失败:', err)
      that.setData({ isLoading: false })
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      })
    })
  },

  viewTaskDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({
      url: `/pages/task/detail?id=${id}`
    })
  },

  formatDate(dateStr) {
    if (!dateStr) return ''
    const date = new Date(dateStr)
    const year = date.getFullYear()
    const month = (date.getMonth() + 1).toString().padStart(2, '0')
    const day = date.getDate().toString().padStart(2, '0')
    const hour = date.getHours().toString().padStart(2, '0')
    const minute = date.getMinutes().toString().padStart(2, '0')
    return `${year}-${month}-${day} ${hour}:${minute}`
  },

  onReachBottom() {
    if (this.data.hasMore && !this.data.isLoading) {
      this.setData({
        page: this.data.page + 1
      })
      this.loadHistory()
    }
  },

  onPullDownRefresh() {
    this.initPage()
    wx.stopPullDownRefresh()
  }
})
