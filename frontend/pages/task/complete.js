const app = getApp()

Page({
  data: {
    userTaskId: null,
    rewards: null,
    showAnimation: false
  },

  onLoad(options) {
    if (options.user_task_id) {
      this.setData({
        userTaskId: parseInt(options.user_task_id)
      })
    }
    
    if (options.rewards) {
      try {
        const rewards = JSON.parse(decodeURIComponent(options.rewards))
        this.setData({
          rewards: rewards
        })
      } catch (e) {
        console.error('解析奖励失败:', e)
      }
    }
    
    setTimeout(() => {
      this.setData({
        showAnimation: true
      })
    }, 100)
  },

  goToHome() {
    wx.switchTab({
      url: '/pages/index/index'
    })
  },

  goToBadges() {
    wx.navigateTo({
      url: '/pages/profile/badges'
    })
  },

  goToStories() {
    wx.navigateTo({
      url: '/pages/profile/stories'
    })
  },

  goToCoupons() {
    wx.navigateTo({
      url: '/pages/profile/coupons'
    })
  },

  shareTask() {
    this.onShareAppMessage()
  },

  onShareAppMessage() {
    return {
      title: '我在城市盲盒探险完成了一个有趣的任务！',
      path: '/pages/index/index',
      imageUrl: '/assets/share-image.png'
    }
  }
})
