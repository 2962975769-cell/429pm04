const app = getApp()

Page({
  data: {
    formData: {
      title: '',
      description: '',
      task_type: 'exploration',
      latitude: null,
      longitude: null,
      address: ''
    },
    taskTypes: [
      { value: 'exploration', label: '探索', icon: '🔍' },
      { value: 'photo', label: '拍照', icon: '📷' },
      { value: 'quiz', label: '答题', icon: '❓' },
      { value: 'interaction', label: '互动', icon: '💬' }
    ],
    isLoading: false,
    isSubmitting: false
  },

  onLoad() {
    this.initPage()
  },

  initPage() {
    this.getLocation()
  },

  getLocation() {
    const that = this
    wx.getLocation({
      type: 'gcj02',
      success(res) {
        that.setData({
          'formData.latitude': res.latitude,
          'formData.longitude': res.longitude
        })
        
        that.getAddressByLocation(res.latitude, res.longitude)
      },
      fail() {
        wx.showToast({
          title: '请授权位置信息',
          icon: 'none'
        })
      }
    })
  },

  getAddressByLocation(latitude, longitude) {
    const that = this
    wx.request({
      url: 'https://apis.map.qq.com/ws/geocoder/v1/',
      data: {
        location: `${latitude},${longitude}`,
        key: 'YOUR_MAP_KEY'
      },
      success(res) {
        if (res.data.status === 0) {
          that.setData({
            'formData.address': res.data.result.address
          })
        }
      },
      fail(err) {
        console.log('获取地址失败:', err)
      }
    })
  },

  chooseLocation() {
    const that = this
    wx.chooseLocation({
      success(res) {
        that.setData({
          'formData.latitude': res.latitude,
          'formData.longitude': res.longitude,
          'formData.address': res.name || res.address
        })
      },
      fail(err) {
        console.log('选择位置失败:', err)
      }
    })
  },

  onTitleInput(e) {
    this.setData({
      'formData.title': e.detail.value
    })
  },

  onDescriptionInput(e) {
    this.setData({
      'formData.description': e.detail.value
    })
  },

  selectTaskType(e) {
    const type = e.currentTarget.dataset.type
    this.setData({
      'formData.task_type': type
    })
  },

  validateForm() {
    const { title, description, latitude, longitude } = this.data.formData
    
    if (!title || title.trim().length < 5) {
      wx.showToast({
        title: '标题至少5个字',
        icon: 'none'
      })
      return false
    }
    
    if (!description || description.trim().length < 20) {
      wx.showToast({
        title: '描述至少20个字',
        icon: 'none'
      })
      return false
    }
    
    if (!latitude || !longitude) {
      wx.showToast({
        title: '请选择任务位置',
        icon: 'none'
      })
      return false
    }
    
    return true
  },

  submitTask() {
    if (!app.globalData.token) {
      wx.showToast({
        title: '请先登录',
        icon: 'none'
      })
      return
    }
    
    if (!this.validateForm()) {
      return
    }
    
    const that = this
    this.setData({ isSubmitting: true })
    
    wx.showModal({
      title: '确认投稿',
      content: '提交后将进行AI审核，审核通过后将加入公共任务池。确定提交吗？',
      success(res) {
        if (res.confirm) {
          that.doSubmit()
        } else {
          that.setData({ isSubmitting: false })
        }
      },
      fail() {
        that.setData({ isSubmitting: false })
      }
    })
  },

  doSubmit() {
    const that = this
    
    app.request({
      url: '/submissions',
      method: 'POST',
      data: this.data.formData
    }).then(res => {
      that.setData({ isSubmitting: false })
      
      wx.showModal({
        title: '投稿成功',
        content: `您的任务已提交并进行AI审核。\n审核状态：${res.submission.status === 'approved' ? '已通过' : res.submission.status === 'rejected' ? '已拒绝' : '待审核'}`,
        showCancel: false,
        success() {
          wx.navigateBack()
        }
      })
    }).catch(err => {
      console.error('投稿失败:', err)
      that.setData({ isSubmitting: false })
      wx.showToast({
        title: err.message || '投稿失败',
        icon: 'none'
      })
    })
  },

  resetForm() {
    this.setData({
      formData: {
        title: '',
        description: '',
        task_type: 'exploration',
        latitude: null,
        longitude: null,
        address: ''
      }
    })
    this.getLocation()
  }
})
