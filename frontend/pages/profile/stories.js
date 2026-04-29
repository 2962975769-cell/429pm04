const app = getApp()

Page({
  data: {
    stories: [],
    selectedStory: null,
    isLoading: false,
    showStoryDetail: false,
    page: 1,
    pageSize: 10,
    hasMore: true
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadStories()
  },

  initPage() {
    this.setData({
      page: 1,
      hasMore: true,
      stories: [],
      selectedStory: null,
      showStoryDetail: false
    })
    this.loadStories()
  },

  loadStories() {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    app.request({
      url: '/stories',
      data: {
        page: this.data.page,
        per_page: this.data.pageSize
      }
    }).then(res => {
      let stories = that.data.page === 1 
        ? res.stories 
        : [...that.data.stories, ...res.stories]
      
      that.setData({
        stories: stories,
        isLoading: false,
        hasMore: res.stories && res.stories.length >= that.data.pageSize
      })
    }).catch(err => {
      console.error('加载故事失败:', err)
      that.setData({ isLoading: false })
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      })
    })
  },

  viewStoryDetail(e) {
    const storyId = e.currentTarget.dataset.id
    const story = this.data.stories.find(s => s.id === storyId)
    
    if (!story) return
    
    const that = this
    this.setData({ isLoading: true })
    
    app.request({
      url: `/stories/${storyId}`
    }).then(res => {
      that.setData({
        selectedStory: res,
        showStoryDetail: true,
        isLoading: false
      })
    }).catch(err => {
      console.error('加载故事详情失败:', err)
      that.setData({ isLoading: false })
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      })
    })
  },

  closeStoryDetail() {
    this.setData({
      showStoryDetail: false,
      selectedStory: null
    })
  },

  isFragmentUnlocked(fragmentId) {
    if (!this.data.selectedStory || !this.data.selectedStory.fragments) return false
    const fragment = this.data.selectedStory.fragments.find(f => f.id === fragmentId)
    return fragment && fragment.is_unlocked
  },

  onReachBottom() {
    if (this.data.hasMore && !this.data.isLoading) {
      this.setData({
        page: this.data.page + 1
      })
      this.loadStories()
    }
  },

  onPullDownRefresh() {
    this.initPage()
    wx.stopPullDownRefresh()
  }
})
