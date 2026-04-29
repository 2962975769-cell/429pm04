const app = getApp()

Page({
  data: {
    userInfo: null,
    activeTask: null,
    stats: {
      completed_tasks: 0,
      total_points: 0,
      total_badges: 0,
      total_fragments: 0
    },
    nearbyTasks: [],
    location: null,
    isLoading: false,
    boxAnimation: false
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadUserStats()
    this.checkActiveTask()
  },

  initPage() {
    this.setData({
      userInfo: app.globalData.userInfo
    })
    this.getLocation()
    this.loadUserStats()
    this.checkActiveTask()
  },

  getLocation() {
    const that = this
    wx.getLocation({
      type: 'gcj02',
      success(res) {
        that.setData({
          location: {
            latitude: res.latitude,
            longitude: res.longitude
          }
        })
        that.loadNearbyTasks(res.latitude, res.longitude)
      },
      fail() {
        wx.showToast({
          title: '请授权位置信息',
          icon: 'none'
        })
      }
    })
  },

  loadUserStats() {
    if (!app.globalData.token) return
    
    app.request({
      url: '/user/stats'
    }).then(res => {
      this.setData({
        stats: res.stats
      })
    }).catch(err => {
      console.error('加载用户统计失败:', err)
    })
  },

  checkActiveTask() {
    if (!app.globalData.token) return
    
    app.request({
      url: '/tasks/my',
      data: {
        status: 'active'
      }
    }).then(res => {
      if (res.tasks && res.tasks.length > 0) {
        this.setData({
          activeTask: res.tasks[0]
        })
      } else {
        this.setData({
          activeTask: null
        })
      }
    }).catch(err => {
      console.error('检查活跃任务失败:', err)
    })
  },

  loadNearbyTasks(latitude, longitude) {
    if (!app.globalData.token) return
    
    app.request({
      url: '/tasks/nearby',
      data: {
        latitude: latitude,
        longitude: longitude,
        radius: 1000
      }
    }).then(res => {
      this.setData({
        nearbyTasks: res.tasks.slice(0, 3)
      })
    }).catch(err => {
      console.error('加载附近任务失败:', err)
    })
  },

  openBox() {
    if (!this.data.location) {
      this.getLocation()
      return
    }
    
    if (this.data.activeTask) {
      wx.showModal({
        title: '提示',
        content: '您已有进行中的任务，请先完成或放弃当前任务',
        confirmText: '去完成',
        success(res) {
          if (res.confirm) {
            wx.navigateTo({
              url: `/pages/task/detail?id=${this.data.activeTask.id}`
            })
          }
        }
      })
      return
    }
    
    this.setData({
      boxAnimation: true,
      isLoading: true
    })
    
    setTimeout(() => {
      app.request({
        url: '/tasks/open-box',
        method: 'POST',
        data: {
          latitude: this.data.location.latitude,
          longitude: this.data.location.longitude
        }
      }).then(res => {
        this.setData({
          boxAnimation: false,
          isLoading: false,
          activeTask: res.user_task
        })
        
        wx.showModal({
          title: '恭喜获得新任务！',
          content: res.user_task.task.title,
          confirmText: '去完成',
          showCancel: false,
          success() {
            wx.navigateTo({
              url: `/pages/task/detail?id=${res.user_task.id}`
            })
          }
        })
      }).catch(err => {
        this.setData({
          boxAnimation: false,
          isLoading: false
        })
        
        wx.showToast({
          title: err.message || '开启盲盒失败',
          icon: 'none'
        })
      })
    }, 1500)
  },

  goToTaskDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({
      url: `/pages/task/detail?id=${id}`
    })
  },

  goToMap() {
    wx.switchTab({
      url: '/pages/map/map'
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

  onPullDownRefresh() {
    this.initPage()
    wx.stopPullDownRefresh()
  }
})
