const app = getApp()

Page({
  data: {
    coupons: [],
    myCoupons: [],
    currentTab: 'available',
    location: null,
    isLoading: false,
    page: 1,
    pageSize: 10,
    hasMore: true
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadCoupons()
  },

  initPage() {
    this.setData({
      page: 1,
      hasMore: true,
      coupons: [],
      myCoupons: []
    })
    this.getLocation()
    this.loadCoupons()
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
      },
      fail() {
        console.log('获取位置失败')
      }
    })
  },

  loadCoupons() {
    if (!app.globalData.token) return
    
    const that = this
    this.setData({ isLoading: true })
    
    const promises = []
    
    if (this.data.currentTab === 'available') {
      const params = {
        page: this.data.page,
        per_page: this.data.pageSize
      }
      
      if (this.data.location) {
        params.latitude = this.data.location.latitude
        params.longitude = this.data.location.longitude
        params.radius = 5000
      }
      
      promises.push(app.request({
        url: '/coupons',
        data: params
      }))
    } else {
      promises.push(app.request({
        url: '/coupons/my',
        data: {
          status: this.data.currentTab === 'unused' ? 'unused' : (this.data.currentTab === 'used' ? 'used' : ''),
          page: this.data.page,
          per_page: this.data.pageSize
        }
      }))
    }
    
    Promise.all(promises).then(results => {
      const result = results[0]
      
      let coupons = that.data.page === 1 
        ? (result.coupons || [])
        : [...that.data.coupons, ...(result.coupons || [])]
      
      that.setData({
        coupons: coupons,
        isLoading: false,
        hasMore: result.coupons && result.coupons.length >= that.data.pageSize
      })
    }).catch(err => {
      console.error('加载优惠券失败:', err)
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
      hasMore: true,
      coupons: []
    })
    
    this.loadCoupons()
  },

  claimCoupon(e) {
    const couponId = e.currentTarget.dataset.id
    
    if (!app.globalData.token) {
      wx.showToast({
        title: '请先登录',
        icon: 'none'
      })
      return
    }
    
    const that = this
    wx.showModal({
      title: '确认领取',
      content: '确定要领取这张优惠券吗？',
      success(res) {
        if (res.confirm) {
          that.setData({ isLoading: true })
          
          app.request({
            url: `/coupons/${couponId}/claim`,
            method: 'POST'
          }).then(response => {
            that.setData({ isLoading: false })
            wx.showToast({
              title: '领取成功',
              icon: 'success'
            })
          }).catch(err => {
            console.error('领取优惠券失败:', err)
            that.setData({ isLoading: false })
            wx.showToast({
              title: err.message || '领取失败',
              icon: 'none'
            })
          })
        }
      }
    })
  },

  useCoupon(e) {
    const userCouponId = e.currentTarget.dataset.id
    
    wx.showModal({
      title: '确认使用',
      content: '确定要使用这张优惠券吗？使用后将无法恢复。',
      success(res) {
        if (res.confirm) {
          app.request({
            url: `/coupons/${userCouponId}/use`,
            method: 'POST'
          }).then(response => {
            wx.showToast({
              title: '使用成功',
              icon: 'success'
            })
          }).catch(err => {
            console.error('使用优惠券失败:', err)
            wx.showToast({
              title: err.message || '使用失败',
              icon: 'none'
            })
          })
        }
      }
    })
  },

  getDiscountText(coupon) {
    if (!coupon) return ''
    
    if (coupon.discount_type === 'percentage') {
      return `${coupon.discount_value}折`
    } else if (coupon.discount_type === 'fixed') {
      return `减${coupon.discount_value}元`
    } else if (coupon.discount_type === 'free') {
      return '免费'
    }
    return ''
  },

  getValidPeriod(coupon) {
    if (!coupon) return ''
    
    let text = ''
    if (coupon.valid_from) {
      text += coupon.valid_from.substring(0, 10)
    }
    if (coupon.valid_to) {
      text += ` 至 ${coupon.valid_to.substring(0, 10)}`
    }
    return text || '长期有效'
  },

  onReachBottom() {
    if (this.data.hasMore && !this.data.isLoading) {
      this.setData({
        page: this.data.page + 1
      })
      this.loadCoupons()
    }
  },

  onPullDownRefresh() {
    this.initPage()
    wx.stopPullDownRefresh()
  }
})
