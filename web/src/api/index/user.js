/**
 * api
 */
import axios from '@/utils/request.js'

const api = {
  registerApi: '/myapp/index/user/register',
  loginApi: '/myapp/index/user/login',
  logoutApi: '/myapp/index/user/logout',
  infoApi: '/myapp/index/user/info',
  getUserProfileApi: '/myapp/index/user/getUserProfile',
  updateApi: '/myapp/index/user/update',
  updatePwdApi: '/myapp/index/user/updatePwd',
  rechargeCreateApi: '/myapp/index/recharge/create',
  rechargePayApi: '/myapp/index/recharge/pay',
  rechargeListApi: '/myapp/index/recharge/list',
  rechargeDetailApi: '/myapp/index/recharge/detail',
  rechargeCancelApi: '/myapp/index/recharge/cancel',
}

export const registerApi = function (data) {
  return axios({
    url: api.registerApi,
    method: 'post',
    data: data
  })
}

export const loginApi = function (data) {
  return axios({
    url: api.loginApi,
    method: 'post',
    data: data
  })
}

export const logoutApi = function () {
  return axios({
    url: api.logoutApi,
    method: 'post'
  })
}

export const infoApi = function (params) {
  return axios({
    url: api.infoApi,
    method: 'get',
    params: params
  })
}

export const getUserProfileApi = function (params) {
  return axios({
    url: api.getUserProfileApi,
    method: 'get',
    params: params
  })
}

export const updateApi = function (params, data) {
  return axios({
    url: api.updateApi,
    method: 'post',
    headers: {
      'Content-Type': 'multipart/form-data;charset=utf-8'
    },
    params: params,
    data: data
  })
}

export const updatePwdApi = function (params, data) {
  return axios({
    url: api.updatePwdApi,
    method: 'post',
    headers: {
      'Content-Type': 'multipart/form-data;charset=utf-8'
    },
    params: params,
    data: data
  })
}

export const rechargeCreateApi = function (data) {
  return axios({
    url: api.rechargeCreateApi,
    method: 'post',
    data: data
  })
}

export const rechargePayApi = function (data) {
  return axios({
    url: api.rechargePayApi,
    method: 'post',
    data: data
  })
}

export const rechargeListApi = function (params) {
  return axios({
    url: api.rechargeListApi,
    method: 'get',
    params: params
  })
}

export const rechargeDetailApi = function (params) {
  return axios({
    url: api.rechargeDetailApi,
    method: 'get',
    params: params
  })
}

export const rechargeCancelApi = function (data) {
  return axios({
    url: api.rechargeCancelApi,
    method: 'post',
    data: data
  })
}
