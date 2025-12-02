export function getToken() {
  return uni.getStorageSync('token')
}

export function setToken(token) {
  uni.setStorageSync('token', token)
}

export function removeToken() {
  uni.removeStorageSync('token')
}

export function checkLogin() {
  const token = getToken()
  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1]
  
  const whiteList = ['/pages/login/index']
  const currentPath = '/' + currentPage?.route
  
  if (!token && !whiteList.includes(currentPath)) {
    uni.reLaunch({ url: '/pages/login/index' })
    return false
  }
  return true
}

export function navigateToLogin() {
  uni.reLaunch({ url: '/pages/login/index' })
}
