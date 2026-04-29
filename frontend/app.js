App({
  globalData: {
    userInfo: null,
    token: null,
    baseUrl: 'http://localhost:5000/api',
    isLoggedIn: false
  },

  onLaunch() {
    this.checkLoginStatus()
  },

  checkLoginStatus() {
    const token = wx.getStorageSync('token')
    const userInfo = wx.getStorageSync('userInfo')
    
    if (token && userInfo) {
      this.globalData.token = token
      this.globalData.userInfo = userInfo
      this.globalData.isLoggedIn = true
    } else {
      this.login()
    }
  },

  login() {
    const that = this
    wx.login({
      success(res) {
        if (res.code) {
          wx.request({
            url: `${that.globalData.baseUrl}/auth/login`,
            method: 'POST',
            data: {
              code: res.code
            },
            success(response) {
              if (response.data.access_token) {
                that.globalData.token = response.data.access_token
                that.globalData.userInfo = response.data.user
                that.globalData.isLoggedIn = true
                
                wx.setStorageSync('token', response.data.access_token)
                wx.setStorageSync('userInfo', response.data.user)
                
                that.getUserProfile()
              }
            },
            fail(error) {
              console.error('登录失败:', error)
              wx.showToast({
                title: '登录失败',
                icon: 'none'
              })
            }
          })
        }
      }
    })
  },

  getUserProfile() {
    const that = this
    wx.getUserProfile({
      desc: '用于完善用户资料',
      success(res) {
        that.updateUserInfo({
          nickname: res.userInfo.nickName,
          avatar_url: res.userInfo.avatarUrl
        })
      }
    })
  },

  updateUserInfo(data) {
    const that = this
    wx.request({
      url: `${this.globalData.baseUrl}/auth/profile`,
      method: 'PUT',
      header: {
        'Authorization': `Bearer ${this.globalData.token}`
      },
      data: data,
      success(res) {
        if (res.data) {
          that.globalData.userInfo = res.data
          wx.setStorageSync('userInfo', res.data)
        }
      }
    })
  },

  request(options) {
    const that = this
    const token = this.globalData.token
    
    return new Promise((resolve, reject) => {
      wx.request({
        url: `${this.globalData.baseUrl}${options.url}`,
        method: options.method || 'GET',
        header: {
          'Content-Type': 'application/json',
          ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
          ...options.header
        },
        data: options.data,
        success(res) {
          if (res.statusCode === 200) {
            resolve(res.data)
          } else if (res.statusCode === 401) {
            that.globalData.isLoggedIn = false
            wx.removeStorageSync('token')
            wx.removeStorageSync('userInfo')
            wx.showToast({
              title: '请重新登录',
              icon: 'none'
            })
            reject(new Error('未授权'))
          } else {
            reject(new Error(res.data.error || '请求失败'))
          }
        },
        fail(error) {
          reject(error)
        }
      })
    })
  }
})
