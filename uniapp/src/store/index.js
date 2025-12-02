import { createStore } from 'vuex'

const store = createStore({
  state: {
    token: uni.getStorageSync('token') || '',
    userInfo: uni.getStorageSync('userInfo') || null,
    currentPet: uni.getStorageSync('currentPet') || null,
    pets: []
  },
  
  getters: {
    isLoggedIn: state => !!state.token,
    currentPetId: state => state.currentPet?.id || null
  },
  
  mutations: {
    SET_TOKEN(state, token) {
      state.token = token
      uni.setStorageSync('token', token)
    },
    
    SET_USER_INFO(state, userInfo) {
      state.userInfo = userInfo
      uni.setStorageSync('userInfo', userInfo)
    },
    
    SET_CURRENT_PET(state, pet) {
      state.currentPet = pet
      uni.setStorageSync('currentPet', pet)
    },
    
    SET_PETS(state, pets) {
      state.pets = pets
    },
    
    LOGOUT(state) {
      state.token = ''
      state.userInfo = null
      state.currentPet = null
      state.pets = []
      uni.removeStorageSync('token')
      uni.removeStorageSync('userInfo')
      uni.removeStorageSync('currentPet')
    }
  },
  
  actions: {
    login({ commit }, { token, user }) {
      commit('SET_TOKEN', token)
      commit('SET_USER_INFO', user)
    },
    
    logout({ commit }) {
      commit('LOGOUT')
      uni.reLaunch({ url: '/pages/login/index' })
    },
    
    setCurrentPet({ commit }, pet) {
      commit('SET_CURRENT_PET', pet)
    },
    
    setPets({ commit }, pets) {
      commit('SET_PETS', pets)
      if (pets.length > 0 && !uni.getStorageSync('currentPet')) {
        const primaryPet = pets.find(p => p.is_primary) || pets[0]
        commit('SET_CURRENT_PET', primaryPet)
      }
    }
  }
})

export default store
