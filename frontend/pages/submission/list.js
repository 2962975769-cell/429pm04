const app = getApp()

Page({
  data: {
    submissions: [],
    isLoading: false,
    page: 1,
    pageSize: 10,
    hasMore: true
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadSubmissions()
  },

  initPage() {
    this.setData({
      page: 1,
      hasMore: true,
      submissions: []
    })
    this.loadSubmissions()
  },

  loadSubmissions() {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    app.request({
      url: '/submissions',
      data: {
        page: this.data.page,
        per_page: this.data.pageSize
      }
    }).then(res => {
      let submissions = that.data.page === 1 
        ? res.submissions 
        : [...that.data.submissions, ...res.submissions]
      
      that.setData({
        submissions: submissions,
        isLoading: false,
        hasMore: res.submissions && res.submissions.length >= that.data.pageSize
      })
    }).catch(err => {
      console.error('加载投稿列表失败:', err)
      that.setData({ isLoading: false })
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      })
    })
  },

  getStatusText(status) {
    const texts = {
      pending: '待审核',
      approved: '已通过',
      rejected: '已拒绝'
    }
    return texts[status] || '未知'
  },

  getStatusClass(status) {
    const classes = {
      pending: 'status-pending',
      approved: 'status-approved',
      rejected: 'status-rejected'
    }
    return classes[status] || ''
  },

  viewSubmissionDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({
      url: `/pages/submission/detail?id=${id}`
    })
  },

  goToCreate() {
    wx.navigateTo({
      url: '/pages/submission/create'
    })
  },

  onReachBottom() {
    if (this.data.hasMore && !this.data.isLoading) {
      this.setData({
        page: this.data.page + 1
      })
      this.loadSubmissions()
    }
  },

  onPullDownRefresh() {
    this.initPage()
    wx.stopPullDownRefresh()
  }
})
