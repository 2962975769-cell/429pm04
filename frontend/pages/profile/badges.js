const app = getApp()

Page({
  data: {
    badges: [],
    myBadges: [],
    currentTab: 'all',
    isLoading: false,
    page: 1,
    pageSize: 10,
    hasMore: true
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadBadges()
  },

  initPage() {
    this.setData({
      page: 1,
      hasMore: true,
      badges: [],
      myBadges: []
    })
    this.loadBadges()
  },

  loadBadges() {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    const promises = []
    
    promises.push(app.request({
      url: '/badges',
      data: {
        page: this.data.page,
        per_page: this.data.pageSize
      }
    }))
    
    promises.push(app.request({
      url: '/badges/my',
      data: {
        page: 1,
        per_page: 100
      }
    }))
    
    Promise.all(promises).then(results => {
      const badgesResult = results[0]
      const myBadgesResult = results[1]
      
      let badges = that.data.currentTab === 'all' && that.data.page === 1 
        ? badgesResult.badges 
        : that.data.badges
      
      if (that.data.currentTab === 'all' && that.data.page > 1) {
        badges = [...badges, ...badgesResult.badges]
      }
      
      that.setData({
        badges: badges,
        myBadges: myBadgesResult.badges || [],
        isLoading: false,
        hasMore: badgesResult.badges && badgesResult.badges.length >= that.data.pageSize
      })
    }).catch(err => {
      console.error('加载徽章失败:', err)
      that.setData({ isLoading: false })
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      })
    })
  },

  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    if (tab === this.data.currentTab) return
    
    this.setData({
      currentTab: tab,
      page: 1,
      hasMore: true
    })
    
    if (tab === 'all') {
      this.setData({ badges: [] })
      this.loadBadges()
    }
  },

  getFilteredBadges() {
    if (this.data.currentTab === 'my') {
      return this.data.myBadges
    }
    return this.data.badges
  },

  isBadgeUnlocked(badgeId) {
    return this.data.myBadges.some(ub => ub.badge_id === badgeId || ub.id === badgeId)
  },

  getBadgeRarityText(rarity) {
    const texts = {
      common: '普通',
      rare: '稀有',
      epic: '史诗',
      legendary: '传说'
    }
    return texts[rarity] || '普通'
  },

  goToBadgeDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.showToast({
      title: '徽章详情功能开发中',
      icon: 'none'
    })
  },

  onReachBottom() {
    if (this.data.currentTab === 'all' && this.data.hasMore && !this.data.isLoading) {
      this.setData({
        page: this.data.page + 1
      })
      this.loadBadges()
    }
  },

  onPullDownRefresh() {
    this.initPage()
    wx.stopPullDownRefresh()
  }
})
