const app = getApp()

Page({
  data: {
    markers: [],
    polyline: [],
    circles: [],
    location: null,
    scale: 16,
    nearbyTasks: [],
    selectedTask: null,
    isLoading: false,
    showTaskPanel: false
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    if (this.data.location) {
      this.loadNearbyTasks()
    }
  },

  initPage() {
    this.getLocation()
  },

  getLocation() {
    const that = this
    wx.getLocation({
      type: 'gcj02',
      success(res) {
        const location = {
          latitude: res.latitude,
          longitude: res.longitude
        }
        that.setData({
          location: location
        })
        that.loadNearbyTasks()
        that.updateMapMarkers(location)
      },
      fail() {
        wx.showToast({
          title: '请授权位置信息',
          icon: 'none'
        })
        that.setData({
          location: {
            latitude: 39.9042,
            longitude: 116.4074
          }
        })
      }
    })
  },

  updateMapMarkers(location) {
    const that = this
    const markers = []
    
    markers.push({
      id: -1,
      latitude: location.latitude,
      longitude: location.longitude,
      iconPath: '/assets/icons/current-location.png',
      width: 40,
      height: 40,
      callout: {
        content: '当前位置',
        fontSize: 12,
        borderRadius: 4,
        bgColor: '#4A90D9',
        color: '#ffffff',
        padding: 8,
        display: 'ALWAYS'
      }
    })
    
    this.data.nearbyTasks.forEach((task, index) => {
      markers.push({
        id: index,
        latitude: task.latitude,
        longitude: task.longitude,
        iconPath: that.getTaskIcon(task.task_type),
        width: 36,
        height: 36,
        callout: {
          content: task.title,
          fontSize: 12,
          borderRadius: 4,
          bgColor: '#ffffff',
          color: '#333333',
          padding: 6,
          display: 'BYCLICK',
          boxShadow: true
        }
      })
    })
    
    this.setData({
      markers: markers
    })
  },

  getTaskIcon(taskType) {
    const icons = {
      exploration: '/assets/icons/task-exploration.png',
      photo: '/assets/icons/task-photo.png',
      quiz: '/assets/icons/task-quiz.png',
      interaction: '/assets/icons/task-interaction.png'
    }
    return icons[taskType] || '/assets/icons/task-default.png'
  },

  loadNearbyTasks() {
    if (!app.globalData.token || !this.data.location) return
    
    const that = this
    this.setData({ isLoading: true })
    
    app.request({
      url: '/tasks/nearby',
      data: {
        latitude: this.data.location.latitude,
        longitude: this.data.location.longitude,
        radius: 2000
      }
    }).then(res => {
      that.setData({
        nearbyTasks: res.tasks,
        isLoading: false
      })
      that.updateMapMarkers(that.data.location)
    }).catch(err => {
      console.error('加载附近任务失败:', err)
      that.setData({ isLoading: false })
      wx.showToast({
        title: '加载任务失败',
        icon: 'none'
      })
    })
  },

  markertap(e) {
    const markerId = e.detail.markerId
    
    if (markerId === -1) return
    
    const task = this.data.nearbyTasks[markerId]
    if (task) {
      this.setData({
        selectedTask: task,
        showTaskPanel: true
      })
    }
  },

  regionchange(e) {
    if (e.type === 'end' && e.causedBy === 'drag') {
      this.mapCtx = wx.createMapContext('taskMap')
      this.mapCtx.getCenterLocation({
        success: (res) => {
          this.setData({
            location: {
              latitude: res.latitude,
              longitude: res.longitude
            }
          })
          this.loadNearbyTasks()
        }
      })
    }
  },

  locateToMe() {
    const that = this
    wx.getLocation({
      type: 'gcj02',
      success(res) {
        const location = {
          latitude: res.latitude,
          longitude: res.longitude
        }
        that.setData({
          location: location
        })
        that.mapCtx = wx.createMapContext('taskMap')
        that.mapCtx.moveToLocation()
        that.loadNearbyTasks()
      }
    })
  },

  closeTaskPanel() {
    this.setData({
      showTaskPanel: false,
      selectedTask: null
    })
  },

  goToTaskDetail() {
    if (this.data.selectedTask) {
      wx.navigateTo({
        url: `/pages/task/detail?id=${this.data.selectedTask.id}`
      })
    }
  },

  onPullDownRefresh() {
    this.loadNearbyTasks()
    wx.stopPullDownRefresh()
  }
})
