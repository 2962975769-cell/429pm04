const app = getApp()

Page({
  data: {
    activeTask: null,
    completedTasks: [],
    pendingTasks: [],
    currentTab: 'active',
    isLoading: false,
    page: 1,
    pageSize: 10,
    hasMore: true
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadTasks()
  },

  initPage() {
    this.setData({
      page: 1,
      hasMore: true
    })
    this.loadTasks()
  },

  loadTasks() {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    const promises = []
    
    promises.push(app.request({
      url: '/tasks/my',
      data: {
        status: 'active',
        page: 1,
        per_page: 1
      }
    }))
    
    if (this.data.currentTab === 'completed') {
      promises.push(app.request({
        url: '/tasks/my',
        data: {
          status: 'completed',
          page: this.data.page,
          per_page: this.data.pageSize
        }
      }))
    }
    
    Promise.all(promises).then(results => {
      const activeResult = results[0]
      const activeTask = activeResult.tasks && activeResult.tasks.length > 0 
        ? activeResult.tasks[0] 
        : null
      
      let completedTasks = that.data.completedTasks
      let hasMore = true
      
      if (that.data.currentTab === 'completed' && results.length > 1) {
        const completedResult = results[1]
        completedTasks = that.data.page === 1 
          ? completedResult.tasks 
          : [...completedTasks, ...completedResult.tasks]
        hasMore = completedResult.tasks.length >= that.data.pageSize
      }
      
      that.setData({
        activeTask: activeTask,
        completedTasks: completedTasks,
        isLoading: false,
        hasMore: hasMore
      })
    }).catch(err => {
      console.error('加载任务失败:', err)
      that.setData({ isLoading: false })
    })
  },

  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    if (tab === this.data.currentTab) return
    
    this.setData({
      currentTab: tab,
      page: 1,
      hasMore: true,
      completedTasks: []
    })
    
    this.loadTasks()
  },

  goToTaskDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({
      url: `/pages/task/detail?id=${id}`
    })
  },

  onReachBottom() {
    if (this.data.currentTab === 'completed' && this.data.hasMore && !this.data.isLoading) {
      this.setData({
        page: this.data.page + 1
      })
      this.loadTasks()
    }
  },

  onPullDownRefresh() {
    this.initPage()
    wx.stopPullDownRefresh()
  }
})
