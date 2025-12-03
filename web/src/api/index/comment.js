/**
 * api
 */
import axios from '@/utils/request.js'

const api = {
  listApi: '/myapp/index/comment/list',
  listMyCommentsApi: '/myapp/index/comment/listMyComments',
  listRepliesToMeApi: '/myapp/index/comment/listRepliesToMe',
  createApi: '/myapp/index/comment/create',
  deleteApi: '/myapp/index/comment/delete',
  likeApi: '/myapp/index/comment/like',
  markAsReadApi: '/myapp/index/comment/markAsRead',
}

/**
 * 列表
 */
export const listApi = function (params) {
  return axios({
    url: api.listApi,
    method: 'get',
    params: params
  })
}

/**
 * 新建
 */
export const createApi = function (data) {
  // 将数据转换为 FormData 格式
  const formData = new FormData()
  if (data.content) {
    formData.append('content', data.content)
  }
  if (data.book) {
    formData.append('book', data.book)
  }
  if (data.user) {
    formData.append('user', data.user)
  }
  if (data.parent_comment) {
    formData.append('parent_comment', data.parent_comment)
  }
  return axios({
    url: api.createApi,
    method: 'post',
    headers: {
      'Content-Type': 'multipart/form-data;charset=utf-8'
    },
    data: formData
  })
}

/**
 * 删除
 */
export const deleteApi = function (params) {
  return axios({
    url: api.deleteApi,
    method: 'post',
    params: params
  })
}

/**
 * like
 */
export const likeApi = function (params) {
  return axios({
    url: api.likeApi,
    method: 'post',
    params: params
  })
}

/**
 * listMyCommentsApi
 */
export const listMyCommentsApi = function (params) {
  return axios({
    url: api.listMyCommentsApi,
    method: 'get',
    params: params
  })
}

/**
 * 获取回复我的评论
 */
export const listRepliesToMeApi = function (params) {
  return axios({
    url: api.listRepliesToMeApi,
    method: 'get',
    params: params
  })
}

/**
 * 标记回复为已读
 */
export const markAsReadApi = function (params) {
  return axios({
    url: api.markAsReadApi,
    method: 'post',
    params: params
  })
}
