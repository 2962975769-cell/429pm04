const app = getApp()

Page({
  data: {
    userTaskId: null,
    userTask: null,
    location: null,
    isLoading: false,
    remainingTime: 0,
    timer: null,
    proofImage: null,
    proofText: '',
    showCompleteModal: false
  },

  onLoad(options) {
    if (options.id) {
      this.setData({
        userTaskId: parseInt(options.id)
      })
      this.loadTaskDetail(parseInt(options.id))
      this.getLocation()
    }
  },

  onUnload() {
    if (this.data.timer) {
      clearInterval(this.data.timer)
    }
  },

  loadTaskDetail(userTaskId) {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    app.request({
      url: `/tasks/${userTaskId}`
    }).then(res => {
      that.setData({
        userTask: res,
        isLoading: false
      })
      
      if (res.status === 'active') {
        that.startTimer(res)
      }
    }).catch(err => {
      console.error('加载任务详情失败:', err)
      that.setData({ isLoading: false })
      wx.showToast({
        title: '加载失败',
        icon: 'none'
      })
    })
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
      }
    })
  },

  startTimer(userTask) {
    if (!userTask.started_at || !userTask.task.time_limit) return
    
    const that = this
    const startTime = new Date(userTask.started_at).getTime()
    const timeLimit = userTask.task.time_limit * 1000
    const endTime = startTime + timeLimit
    
    const timer = setInterval(() => {
      const now = Date.now()
      const remaining = Math.max(0, endTime - now)
      
      that.setData({
        remainingTime: remaining
      })
      
      if (remaining <= 0) {
        clearInterval(timer)
        wx.showModal({
          title: '任务超时',
          content: '您的任务已超时，无法完成',
          showCancel: false,
          success() {
            wx.navigateBack()
          }
        })
      }
    }, 1000)
    
    this.setData({
      timer: timer
    })
  },

  formatTime(ms) {
    const seconds = Math.floor(ms / 1000)
    const minutes = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  },

  chooseImage() {
    const that = this
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      success(res) {
        const tempFilePath = res.tempFiles[0].tempFilePath
        that.setData({
          proofImage: tempFilePath
        })
      }
    })
  },

  previewImage() {
    if (this.data.proofImage) {
      wx.previewImage({
        urls: [this.data.proofImage]
      })
    }
  },

  onProofTextInput(e) {
    this.setData({
      proofText: e.detail.value
    })
  },

  showCompleteConfirm() {
    if (!this.data.proofImage && !this.data.proofText.trim()) {
      wx.showToast({
        title: '请上传图片或填写文字说明',
        icon: 'none'
      })
      return
    }
    
    if (!this.data.location) {
      wx.showToast({
        title: '请授权位置信息',
        icon: 'none'
      })
      return
    }
    
    this.setData({
      showCompleteModal: true
    })
  },

  hideCompleteModal() {
    this.setData({
      showCompleteModal: false
    })
  },

  submitTask() {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    const submitData = {
      latitude: this.data.location.latitude,
      longitude: this.data.location.longitude,
      proof_text: this.data.proofText
    }
    
    if (this.data.proofImage) {
      wx.uploadFile({
        url: `${app.globalData.baseUrl}/tasks/${this.data.userTaskId}/complete`,
        filePath: this.data.proofImage,
        name: 'proof_image',
        header: {
          'Authorization': `Bearer ${app.globalData.token}`
        },
        formData: submitData,
        success(res) {
          const data = JSON.parse(res.data)
          if (res.statusCode === 200) {
            that.setData({
              isLoading: false,
              showCompleteModal: false
            })
            
            wx.redirectTo({
              url: `/pages/task/complete?user_task_id=${that.data.userTaskId}&rewards=${encodeURIComponent(JSON.stringify(data.rewards))}`
            })
          } else {
            that.setData({ isLoading: false })
            wx.showToast({
              title: data.error || '提交失败',
              icon: 'none'
            })
          }
        },
        fail(err) {
          console.error('上传失败:', err)
          that.setData({ isLoading: false })
          wx.showToast({
            title: '上传失败',
            icon: 'none'
          })
        }
      })
    } else {
      app.request({
        url: `/tasks/${this.data.userTaskId}/complete`,
        method: 'POST',
        data: submitData
      }).then(res => {
        that.setData({
          isLoading: false,
          showCompleteModal: false
        })
        
        wx.redirectTo({
          url: `/pages/task/complete?user_task_id=${that.data.userTaskId}&rewards=${encodeURIComponent(JSON.stringify(res.rewards))}`
        })
      }).catch(err => {
        console.error('提交失败:', err)
        that.setData({ isLoading: false })
        wx.showToast({
          title: err.message || '提交失败',
          icon: 'none'
        })
      })
    }
  },

  giveUpTask() {
    const that = this
    wx.showModal({
      title: '确认放弃',
      content: '放弃后将无法获得积分和奖励，确定要放弃吗？',
      success(res) {
        if (res.confirm) {
          wx.navigateBack()
        }
      }
    })
  },

  openNavigation() {
    if (!this.data.userTask || !this.data.userTask.task) return
    
    const task = this.data.userTask.task
    wx.openLocation({
      latitude: task.latitude,
      longitude: task.longitude,
      name: task.title,
      address: task.address || '任务地点'
    })
  },

  onShareAppMessage() {
    return {
      title: '我在城市盲盒探险发现了一个有趣的任务！',
      path: '/pages/index/index'
    }
  }
})
