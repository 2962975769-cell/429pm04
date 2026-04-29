const app = getApp()

Page({
  data: {
    userInfo: null,
    stats: {
      completed_tasks: 0,
      total_points: 0,
      total_badges: 0,
      total_fragments: 0
    },
    isLoading: false
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadUserStats()
  },

  initPage() {
    this.setData({
      userInfo: app.globalData.userInfo
    })
    this.loadUserStats()
  },

  loadUserStats() {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    app.request({
      url: '/user/stats'
    }).then(res => {
      that.setData({
        stats: res.stats,
        isLoading: false
      })
    }).catch(err => {
      console.error('加载用户统计失败:', err)
      that.setData({ isLoading: false })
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

  goToHistory() {
    wx.navigateTo({
      url: '/pages/profile/history'
    })
  },

  goToSubmissions() {
    wx.navigateTo({
      url: '/pages/submission/list'
    })
  },

  goToCreateSubmission() {
    wx.navigateTo({
      url: '/pages/submission/create'
    })
  },

  chooseAvatar() {
    const that = this
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      success(res) {
        const tempFilePath = res.tempFiles[0].tempFilePath
        
        wx.uploadFile({
          url: `${app.globalData.baseUrl}/auth/profile`,
          filePath: tempFilePath,
          name: 'avatar',
          header: {
            'Authorization': `Bearer ${app.globalData.token}`
          },
          success(uploadRes) {
            const data = JSON.parse(uploadRes.data)
            if (uploadRes.statusCode === 200) {
              that.setData({
                userInfo: data
              })
              app.globalData.userInfo = data
              wx.setStorageSync('userInfo', data)
              wx.showToast({
                title: '头像更新成功',
                icon: 'success'
              })
            }
          },
          fail(err) {
            console.error('上传头像失败:', err)
            wx.showToast({
              title: '上传失败',
              icon: 'none'
            })
          }
        })
      }
    })
  },

  editNickname() {
    const that = this
    wx.showModal({
      title: '修改昵称',
      editable: true,
      placeholderText: this.data.userInfo.nickname || '请输入昵称',
      success(res) {
        if (res.confirm && res.content.trim()) {
          app.request({
            url: '/auth/profile',
            method: 'PUT',
            data: {
              nickname: res.content.trim()
            }
          }).then(response => {
            that.setData({
              userInfo: response
            })
            app.globalData.userInfo = response
            wx.setStorageSync('userInfo', response)
            wx.showToast({
              title: '昵称更新成功',
              icon: 'success'
            })
          }).catch(err => {
            console.error('更新昵称失败:', err)
            wx.showToast({
              title: '更新失败',
              icon: 'none'
            })
          })
        }
      }
    })
  },

  logout() {
    wx.showModal({
      title: '退出登录',
      content: '确定要退出登录吗？',
      success(res) {
        if (res.confirm) {
          app.globalData.token = null
          app.globalData.userInfo = null
          app.globalData.isLoggedIn = false
          wx.removeStorageSync('token')
          wx.removeStorageSync('userInfo')
          
          wx.showToast({
            title: '已退出登录',
            icon: 'success'
          })
          
          setTimeout(() => {
            app.login()
          }, 1500)
        }
      }
    })
  },

  onPullDownRefresh() {
    this.initPage()
    wx.stopPullDownRefresh()
  }
})
