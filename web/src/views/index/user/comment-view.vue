<template>
  <div class="content-list">
    <div class="list-title">
      <span>我的评论</span>
      <div class="title-badge" v-if="unreadCount > 0">
        <span class="badge-text">{{ unreadCount }}</span>
      </div>
    </div>
    
    <div class="tabs-container">
      <div class="tabs">
        <span 
          :class="['tab-item', { 'active': activeTab === 'myComments' }]"
          @click="activeTab = 'myComments'"
        >
          我的评论
        </span>
        <span 
          :class="['tab-item', { 'active': activeTab === 'repliesToMe' }]"
          @click="activeTab = 'repliesToMe'"
        >
          回复我的
          <span class="unread-badge" v-if="repliesToMeUnreadCount > 0">{{ repliesToMeUnreadCount }}</span>
        </span>
      </div>
    </div>
    
    <div class="list-content">
        <a-spin :spinning="loading" style="min-height: 200px;">
        <!-- 我的评论 -->
        <div v-show="activeTab === 'myComments'" class="comment-section">
          <div v-if="myComments.length === 0" class="empty-state">
            <p>还没有发表过评论</p>
          </div>
          <div v-else class="comment-list">
            <div class="comment-item" v-for="item in myComments" :key="item.id">
              <div class="comment-header">
                <img :src="getAvatarUrl(item.user_avatar)" class="avatar" @click="handleUserProfile(item.user_id)">
                <div class="comment-info">
                  <div class="comment-meta">
                    <span class="book-title" @click="handleClickTitle(item)">《{{ item.title }}》</span>
                    <span class="time">{{ item.comment_time }}</span>
                  </div>
                  <div class="comment-content-text">{{ item.content }}</div>
                  <div class="comment-actions">
                    <span class="action-btn" @click="handleClickTitle(item)">查看详情</span>
                    <span class="action-btn delete-btn" @click="deleteComment(item.id)">删除</span>
                    <span 
                      :class="['action-btn like-btn', { 'liked': item.is_liked }]"
                      @click="likeComment(item.id, 'myComments')"
                      :title="item.is_liked ? '点击取消推荐' : '点击推荐'"
                    >
                      👍 {{ item.is_liked ? '取消推荐' : '推荐' }} {{ item.like_count }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 回复我的评论 -->
        <div v-show="activeTab === 'repliesToMe'" class="comment-section">
          <div v-if="repliesToMe.length === 0" class="empty-state">
            <p>还没有人回复你的评论</p>
          </div>
          <div v-else class="comment-list">
            <div 
              class="comment-item reply-item" 
              :class="{ 'unread': !item.is_read }"
              v-for="item in repliesToMe" 
              :key="item.id"
            >
              <div class="comment-header">
                <img :src="getAvatarUrl(item.user_avatar)" class="avatar" @click="handleUserProfile(item.user_id)">
                <div class="comment-info">
                  <div class="comment-meta">
                    <span class="reply-label" v-if="item.parent_username">
                      回复 @{{ item.parent_username }}
                    </span>
                    <span class="book-title" @click="handleClickTitle(item)">《{{ item.title }}》</span>
                    <span class="time">{{ item.comment_time }}</span>
                    <span class="unread-dot" v-if="!item.is_read" title="未读"></span>
                  </div>
                  <div class="comment-content-text">{{ item.content }}</div>
                  <div class="reply-context" v-if="item.parent_comment && typeof item.parent_comment === 'object' && item.parent_comment.content">
                    <div class="reply-to-content">
                      <span class="reply-to-label">原评论：</span>
                      <span class="reply-to-text">{{ item.parent_comment.content }}</span>
                    </div>
                  </div>
                  <div class="comment-actions">
                    <span class="action-btn" @click="startReply(item)">回复</span>
                    <span class="action-btn" @click="handleClickTitle(item)">查看详情</span>
                    <span 
                      :class="['action-btn like-btn', { 'liked': item.is_liked }]"
                      @click="likeComment(item.id, 'repliesToMe')"
                      :title="item.is_liked ? '点击取消推荐' : '点击推荐'"
                    >
                      👍 {{ item.is_liked ? '取消推荐' : '推荐' }} {{ item.like_count }}
                    </span>
                    <span 
                      class="action-btn mark-read-btn" 
                      v-if="!item.is_read"
                      @click="markAsRead(item.id)"
                    >
                      标记已读
                    </span>
                  </div>
                </div>
              </div>
              
              <!-- 回复输入框 -->
              <div class="reply-input-box" v-if="replyingTo === item.id">
                <div class="reply-input">
                  <input 
                    placeholder="回复这条评论..." 
                    class="content-input" 
                    v-model="replyText"
                    @keyup.enter="sendReply(item)"
                    ref="replyInput"
                  >
                  <div class="reply-buttons">
                    <button class="send-btn" @click="sendReply(item)">发送</button>
                    <button class="cancel-btn" @click="cancelReply">取消</button>
                  </div>
                </div>
              </div>
              </div>
            </div>
          </div>
        </a-spin>
    </div>
  </div>
</template>

<script>
import {listMyCommentsApi, listRepliesToMeApi, createApi as createCommentApi, deleteApi as deleteCommentApi, markAsReadApi, likeApi} from '@/api/index/comment'

export default {
  name: 'CommentView',
  data () {
    return {
      loading: false,
      activeTab: 'myComments', // 'myComments' 或 'repliesToMe'
      myComments: [],
      repliesToMe: [],
      replyingTo: null,
      replyText: '',
      currentUserId: null
    }
  },
  computed: {
    unreadCount () {
      return this.repliesToMeUnreadCount
    },
    repliesToMeUnreadCount () {
      return this.repliesToMe.filter(item => !item.is_read).length
    }
  },
  mounted () {
    this.currentUserId = this.$store.state.user.userId
    this.getCommentList()
    this.getRepliesToMe()
  },
  methods: {
    getAvatarUrl (avatar) {
      if (avatar) {
        return this.$BASE_URL + avatar
      }
      return require('@/assets/images/avatar.jpg')
    },
    handleClickTitle (record) {
      let text = this.$router.resolve({name: 'detail', query: {id: record.book}})
      window.open(text.href, '_blank')
    },
    handleUserProfile (userId) {
      if (userId) {
        const text = this.$router.resolve({name: 'userProfile', query: {id: userId}})
        window.open(text.href, '_blank')
      }
    },
    getCommentList () {
      this.loading = true
      const userId = this.$store.state.user.userId
      listMyCommentsApi({userId: userId, order: 'recent'}).then(res => {
        // 确保 is_liked 字段存在，默认为 false
        this.myComments = res.data.map(item => {
          // 如果 is_liked 不存在或不是 true，则设为 false
          const isLiked = Boolean(item.is_liked === true || item.is_liked === 'true' || item.is_liked === 1)
          return {
            ...item,
            is_liked: isLiked
          }
        })
        console.log('我的评论数据:', this.myComments.map(c => ({id: c.id, is_liked: c.is_liked, type: typeof c.is_liked})))
        this.loading = false
      }).catch(err => {
        this.$message.error(err.msg || '网络异常')
        this.loading = false
      })
    },
    getRepliesToMe () {
      const userId = this.$store.state.user.userId
      if (!userId) return
      
      listRepliesToMeApi({userId: userId}).then(res => {
        // 确保 is_liked 字段存在，默认为 false
        this.repliesToMe = res.data.map(item => {
          // 如果 is_liked 不存在或不是 true，则设为 false
          const isLiked = Boolean(item.is_liked === true || item.is_liked === 'true' || item.is_liked === 1)
          return {
            ...item,
            is_liked: isLiked
          }
        })
        console.log('回复我的数据:', this.repliesToMe.map(c => ({id: c.id, is_liked: c.is_liked, type: typeof c.is_liked})))
      }).catch(err => {
        console.log(err)
      })
    },
    startReply (item) {
      this.replyingTo = item.id
      this.replyText = ''
      this.$nextTick(() => {
        if (this.$refs.replyInput) {
          this.$refs.replyInput.focus()
        }
      })
    },
    cancelReply () {
      this.replyingTo = null
      this.replyText = ''
    },
    sendReply (replyItem) {
      let text = this.replyText.trim()
      if (text.length <= 0) {
        return
      }
      let userId = this.$store.state.user.userId
      if (!userId) {
        this.$message.warn('请先登录！')
        return
      }
      
      // 获取book ID（回复我的评论时，使用回复的book ID）
      let bookId = replyItem.book
      
      let data = {
        content: text,
        book: bookId,
        user: userId,
        parent_comment: replyItem.id
      }
      
      createCommentApi(data).then(res => {
        this.$message.success('回复成功')
        this.replyText = ''
        this.replyingTo = null
        this.getRepliesToMe()
        this.getCommentList()
      }).catch(err => {
        console.log(err)
        this.$message.error('回复失败，请重试')
      })
    },
    deleteComment (commentId) {
      if (!this.currentUserId) {
        this.$message.warn('请先登录！')
        return
      }
      
      this.$confirm({
        title: '确认删除',
        content: '确定要删除这条评论吗？删除后无法恢复。',
        onOk: () => {
          deleteCommentApi({id: commentId, userId: this.currentUserId}).then(res => {
            if (res.code === 0) {
              this.$message.success('删除成功')
              this.getCommentList()
              this.getRepliesToMe()
            } else {
              this.$message.error(res.msg || '删除失败')
            }
          }).catch(err => {
            console.log(err)
            this.$message.error('删除失败，请重试')
          })
        }
      })
    },
    markAsRead (commentId) {
      if (!this.currentUserId) {
        return
      }
      
      markAsReadApi({id: commentId, userId: this.currentUserId}).then(res => {
        if (res.code === 0) {
          // 更新本地数据
          const item = this.repliesToMe.find(r => r.id === commentId)
          if (item) {
            item.is_read = true
          }
        }
      }).catch(err => {
        console.log(err)
      })
    },
    likeComment (commentId, tabType) {
      // 确保 userId 存在，从 store 获取
      const userId = this.currentUserId || this.$store.state.user.userId
      
      if (!userId) {
        this.$message.warn('请先登录！')
        return
      }
      
      // 查找评论项
      let item = null
      if (tabType === 'myComments') {
        item = this.myComments.find(c => c.id === commentId)
      } else if (tabType === 'repliesToMe') {
        item = this.repliesToMe.find(r => r.id === commentId)
      }
      
      if (!item) {
        this.$message.error('评论不存在')
        return
      }
      
      // 判断当前状态
      const isLiked = item.is_liked
      
      // 切换推荐状态
      likeApi({commentId: commentId, userId: userId}).then(res => {
        if (res.code === 0) {
          // 更新本地状态
          item.is_liked = res.data && res.data.is_liked !== undefined ? res.data.is_liked : !isLiked
          if (item.is_liked) {
            item.like_count = (item.like_count || 0) + 1
          } else {
            item.like_count = Math.max(0, (item.like_count || 0) - 1)
          }
          
          this.$message.success(isLiked ? '已取消推荐' : '推荐成功')
        } else {
          this.$message.error(res.msg || '操作失败')
        }
      }).catch(err => {
        console.log('操作失败:', err)
        this.$message.error('操作失败，请重试')
      })
    }
  }
}
</script>

<style scoped lang="less">
.flex-view {
  display: flex;
}

.content-list {
  flex: 1;

  .list-title {
    color: #152844;
    font-weight: 600;
    font-size: 18px;
    height: 48px;
    margin-bottom: 4px;
    border-bottom: 1px solid #cedce4;
    display: flex;
    align-items: center;
    position: relative;
    
    .title-badge {
      margin-left: 8px;
      background: #ff4d4f;
      border-radius: 10px;
      padding: 2px 8px;
      min-width: 20px;
      height: 20px;
      display: flex;
      align-items: center;
      justify-content: center;
      
      .badge-text {
        color: #fff;
        font-size: 12px;
        font-weight: 500;
      }
    }
  }
}

.tabs-container {
  margin-bottom: 16px;
  
  .tabs {
    display: flex;
    border-bottom: 1px solid #e8e8e8;
    
    .tab-item {
      padding: 12px 24px;
      cursor: pointer;
      color: #666;
      font-size: 14px;
      position: relative;
      display: flex;
      align-items: center;
      gap: 8px;
      
      &:hover {
        color: #4684e2;
      }
      
      &.active {
        color: #4684e2;
        font-weight: 600;
        
        &::after {
          content: '';
          position: absolute;
          bottom: -1px;
          left: 0;
          right: 0;
          height: 2px;
          background: #4684e2;
        }
      }
      
      .unread-badge {
        background: #ff4d4f;
        color: #fff;
        border-radius: 10px;
        padding: 2px 6px;
        font-size: 12px;
        font-weight: 500;
        min-width: 18px;
        height: 18px;
        display: flex;
        align-items: center;
        justify-content: center;
      }
    }
  }
}

.comment-section {
  .empty-state {
    text-align: center;
    padding: 60px 20px;
    color: #999;
    font-size: 14px;
  }

  .comment-list {
    .comment-item {
      padding: 20px;
      margin-bottom: 12px;
      background: #fff;
      border: 1px solid #e8e8e8;
      border-radius: 8px;
      transition: all 0.3s;
      
      &:hover {
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
      }
      
      &.reply-item {
        border-left: 3px solid #4684e2;
        
        &.unread {
          background: #f0f7ff;
          border-left-color: #ff4d4f;
        }
      }
      
      .comment-header {
        display: flex;

        .avatar {
          width: 40px;
          height: 40px;
          border-radius: 50%;
          margin-right: 12px;
          flex-shrink: 0;
          cursor: pointer;
          transition: opacity 0.3s;
          
          &:hover {
            opacity: 0.8;
          }
        }

        .comment-info {
      flex: 1;
          min-width: 0;

          .comment-meta {
            display: flex;
      align-items: center;
            gap: 12px;
            margin-bottom: 8px;
            flex-wrap: wrap;

            .book-title {
              color: #4684e2;
      font-weight: 600;
      font-size: 14px;
              cursor: pointer;
              
              &:hover {
                text-decoration: underline;
              }
            }
            
            .reply-label {
              color: #666;
              font-size: 13px;
    }

    .time {
              color: #999;
              font-size: 12px;
            }
            
            .unread-dot {
              width: 8px;
              height: 8px;
              background: #ff4d4f;
              border-radius: 50%;
              display: inline-block;
            }
          }
          
          .comment-content-text {
            color: #333;
            font-size: 14px;
            line-height: 24px;
            margin-bottom: 12px;
            word-break: break-word;
          }
          
          .reply-context {
            background: #f5f5f5;
            padding: 10px 12px;
            border-radius: 4px;
            margin-bottom: 12px;
            border-left: 3px solid #d9d9d9;
            
            .reply-to-content {
              .reply-to-label {
                color: #999;
      font-size: 12px;
                margin-right: 6px;
              }
              
              .reply-to-text {
                color: #666;
                font-size: 13px;
              }
            }
          }
          
          .comment-actions {
            display: flex;
            align-items: center;
            gap: 16px;
            flex-wrap: wrap;
            
            .action-btn {
              color: #4684e2;
              font-size: 13px;
              cursor: pointer;
              
              &:hover {
                color: #2d5aa0;
                text-decoration: underline;
              }
              
              &.delete-btn {
                color: #ff4d4f;
                
                &:hover {
                  color: #ff7875;
                }
              }
              
              &.mark-read-btn {
                color: #52c41a;
                
                &:hover {
                  color: #73d13d;
                }
              }
            }
            
            .like-count {
              color: #666;
              font-size: 13px;
            }
            
            .like-btn {
              color: #4684e2;
              cursor: pointer;
              user-select: none;
              
              &:hover:not(.disabled) {
                color: #2d5aa0;
                text-decoration: underline;
              }
              
              &.liked,
              &.disabled {
                color: #999;
                cursor: not-allowed;
                opacity: 0.6;
                
                &:hover {
                  color: #999;
                  text-decoration: none;
                }
              }
            }
          }
        }
      }
      
      .reply-input-box {
        margin-top: 16px;
        padding-top: 16px;
        border-top: 1px dashed #e8e8e8;
        
        .reply-input {
          display: flex;
          flex-direction: column;
          gap: 8px;
          
          .content-input {
            width: 100%;
            padding: 8px 12px;
            border: 1px solid #d9d9d9;
            border-radius: 4px;
            font-size: 14px;
            
            &:focus {
              border-color: #4684e2;
              outline: none;
            }
          }
          
          .reply-buttons {
            display: flex;
            gap: 8px;
            justify-content: flex-end;
            
            .send-btn, .cancel-btn {
              padding: 6px 16px;
              border-radius: 4px;
      font-size: 14px;
              cursor: pointer;
              border: none;
            }
            
            .send-btn {
              background: #4684e2;
              color: #fff;
              
              &:hover {
                background: #2d5aa0;
              }
            }
            
            .cancel-btn {
              background: #f5f5f5;
              color: #666;
              
              &:hover {
                background: #e6e6e6;
              }
            }
          }
        }
      }
    }
  }
}
</style>
