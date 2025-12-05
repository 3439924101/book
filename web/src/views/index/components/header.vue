<template>
  <div class="main-bar-view">
    <div class="logo" @click="$router.push({name:'portal'})">
      <img src="@/assets/images/front-logo.png" class="logo-img">
      <div class="logo-text">
        <span class="logo-title">阅享书屋</span>
        <span class="logo-subtitle">Your Personal Library</span>
      </div>
    </div>
    <div class="search-entry">
      <img src="@/assets/images/search-icon.svg" class="search-icon">
      <input placeholder="请输入关键字" ref="keyword" @keyup.enter="search" />
    </div>
    <div class="right-view">
      <a href="/#/admin" target="__black" class="admin-link">后台入口</a>
      <template v-if="$store.state.user.username">
        <a-dropdown>
          <a class="ant-dropdown-link" @click="e => e.preventDefault()">
            <img :src="userAvatar" class="self-img" >
          </a>
          <a-menu slot="overlay">
            <a-menu-item>
              <a @click="goUserCenter('borrowView')">借阅中心</a>
            </a-menu-item>
            <a-menu-item>
              <a @click="goUserCenter('userInfoEditView')">个人设置</a>
            </a-menu-item>
            <a-menu-item>
              <a @click="quit()">退出</a>
            </a-menu-item>
          </a-menu>
        </a-dropdown>
<!--        <div class="right-icon">-->
<!--          <img src="@/assets/cart-icon.svg">-->
<!--          <span>3</span>-->
<!--        </div>-->
        <!-- 邮箱图标 - 跳转到消息通知 -->
        <div class="right-icon email-icon" @click="goToMessageNotifications">
          <img src="@/assets/images/mail-icon.svg" class="email-icon-img">
          <span class="email-point" v-if="unreadReplyCount > 0"></span>
        </div>
      </template>
      <template v-else>
        <button class="login btn hidden-sm" @click="goLogin()">登录</button>
      </template>

      <div class="right-icon" @click="openMessageDrawer">
        <img src="@/assets/images/message-icon.svg" class="bell-icon">
        <span class="msg-point" v-if="unreadNoticeCount > 0"></span>
      </div>
      <div class="msg-entry">
        <a-drawer
          title="站内消息"
          placement="right"
          :closable="true"
          :maskClosable="true"
          :visible="msgVisible"
          @close="onClose"
        >
          <a-spin :spinning="loading" style="min-height: 200px;">
            <div class="list-content">
              <div class="notification-view">
                <div class="list">
                  <div class="notification-item flex-view" v-for="item in msgData">
                    <!---->
                    <div class="content-box">
                      <div class="header">
                        <span class="title-txt">{{item.title}}</span>
                        <br/>
                        <span class="time">{{ item.create_time }}</span>
                      </div>
                      <div class="head-text">
                      </div>
                      <div class="content">
                        <p>{{ item.content }}</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </a-spin>
        </a-drawer>
      </div>
    </div>
  </div>
</template>

<script>
import {listApi} from '@/api/index/notice'
import {infoApi} from '@/api/index/user'
import {listRepliesToMeApi} from '@/api/index/comment'

export default {
  name: 'Header',
  data () {
    return {
      loading: false,
      msgVisible: false,
      msgData: [],
      userAvatar: require('@/assets/images/avatar.jpg'),
      unreadReplyCount: 0,
      unreadNoticeCount: 0
    }
  },
  mounted () {
    this.getMessageList()
    this.getUserAvatar()
    this.getUnreadReplyCount()
    this.getUnreadNoticeCount()
    // 定期刷新未读数量（每30秒）
    this.unreadTimer = setInterval(() => {
      this.getUnreadReplyCount()
      this.getUnreadNoticeCount()
    }, 30000)
    // 监听站内通知页面标记已读的事件
    this.$root.$on('update-notice-count', this.getUnreadNoticeCount)
    // 监听头像更新事件
    this.$root.$on('update-user-avatar', this.getUserAvatar)
  },
  beforeDestroy () {
    // 清除定时器
    if (this.unreadTimer) {
      clearInterval(this.unreadTimer)
    }
    // 移除事件监听
    this.$root.$off('update-notice-count', this.getUnreadNoticeCount)
    this.$root.$off('update-user-avatar', this.getUserAvatar)
  },
  methods: {
    getUserAvatar () {
      if (this.$store.state.user.userId) {
        infoApi({id: this.$store.state.user.userId}).then(res => {
          if (res.data.avatar) {
            this.userAvatar = this.$BASE_URL + res.data.avatar
          }
        }).catch(err => {
          console.log(err)
        })
      }
    },
    getMessageList () {
      this.loading = true
      listApi().then(res => {
        this.msgData = res.data
        this.loading = false
        // 更新未读消息数量
        this.updateUnreadNoticeCount()
      }).catch(err => {
        console.log(err)
        this.loading = false
      })
    },
    getUnreadNoticeCount () {
      listApi().then(res => {
        if (res.data && Array.isArray(res.data) && res.data.length > 0) {
          // 获取用户上次查看站内消息的时间
          const lastViewTime = this.getLastNoticeViewTime()
          
          // 检查是否有新消息（创建时间晚于上次查看时间）
          const hasNewNotice = res.data.some(notice => {
            if (!notice.create_time) return false
            const noticeTime = new Date(notice.create_time).getTime()
            return noticeTime > lastViewTime
          })
          
          this.unreadNoticeCount = hasNewNotice ? 1 : 0
        } else {
          this.unreadNoticeCount = 0
        }
      }).catch(err => {
        console.log('获取站内消息失败:', err)
        this.unreadNoticeCount = 0
      })
    },
    updateUnreadNoticeCount () {
      // 根据消息列表更新未读数量
      if (this.msgData && Array.isArray(this.msgData) && this.msgData.length > 0) {
        const lastViewTime = this.getLastNoticeViewTime()
        
        const hasNewNotice = this.msgData.some(notice => {
          if (!notice.create_time) return false
          const noticeTime = new Date(notice.create_time).getTime()
          return noticeTime > lastViewTime
        })
        
        this.unreadNoticeCount = hasNewNotice ? 1 : 0
      } else {
        this.unreadNoticeCount = 0
      }
    },
    getLastNoticeViewTime () {
      // 从localStorage获取用户上次查看站内消息的时间
      const userId = this.$store.state.user.userId
      if (!userId) return 0
      
      const key = `last_notice_view_time_${userId}`
      const lastViewTime = localStorage.getItem(key)
      return lastViewTime ? parseInt(lastViewTime, 10) : 0
    },
    setLastNoticeViewTime () {
      // 保存用户当前查看站内消息的时间到localStorage
      const userId = this.$store.state.user.userId
      if (!userId) return
      
      const key = `last_notice_view_time_${userId}`
      localStorage.setItem(key, Date.now().toString())
    },
    openMessageDrawer () {
      // 打开抽屉时，记录查看时间并更新未读数量
      this.msgVisible = true
      this.setLastNoticeViewTime()
      // 延迟一下再更新，确保消息列表已加载
      this.$nextTick(() => {
        this.updateUnreadNoticeCount()
      })
    },
    search () {
      const keyword = this.$refs.keyword.value
      if (this.$route.name === 'search') {
        this.$router.push({name: 'search', query: {keyword: keyword}})
      } else {
        let text = this.$router.resolve({name: 'search', query: {keyword: keyword}})
        window.open(text.href, '_blank')
      }
    },
    goLogin () {
      this.$router.push({name: 'login'})
    },
    goUserCenter (menuName) {
      this.$router.push({name: menuName})
    },
    quit () {
      this.$store.dispatch('Logout').then(res => {
        this.$router.push({name: 'portal'})
      })
    },
    onClose () {
      this.msgVisible = false;
      // 关闭抽屉时也更新未读数量（以防消息列表有更新）
      this.updateUnreadNoticeCount()
    },
    goToMessageNotifications () {
      // 跳转到消息通知页面
      this.$router.push({name: 'commentView'})
    },
    getUnreadReplyCount () {
      const userId = this.$store.state.user.userId
      if (!userId) {
        this.unreadReplyCount = 0
        return
      }
      
      listRepliesToMeApi({userId: userId}).then(res => {
        if (res.data && Array.isArray(res.data)) {
          // 统计未读回复数量
          this.unreadReplyCount = res.data.filter(item => !item.is_read).length
        }
      }).catch(err => {
        console.log('获取未读回复数量失败:', err)
      })
    }
  }
}
</script>

<style scoped lang="less">
.main-bar-view {
  position: fixed;
  top: 0;
  left: 0;
  height: 64px;
  width: 100%;
  background: linear-gradient(90deg, #1f2933 0%, #111827 40%, #0b1726 100%);
  padding: 0 56px;
  z-index: 16;
  display: flex;
  flex-direction: row;
  align-items: center;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
}

.logo {
  display: flex;
  align-items: center;
  margin-right: 40px;
  cursor: pointer;

  .logo-img {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.15);
  }

  .logo-text {
    margin-left: 12px;
    display: flex;
    flex-direction: column;
    line-height: 1.2;
  }

  .logo-title {
    font-size: 18px;
    font-weight: 600;
    color: #f9fafb;
    letter-spacing: 2px;
  }

  .logo-subtitle {
    font-size: 11px;
    color: #9ca3af;
    text-transform: uppercase;
  }
}

.search-entry {
  position: relative;
  flex: 1;
  max-width: 520px;
  height: 40px;
  background: rgba(15, 23, 42, 0.9);
  padding: 0 16px 0 40px;
  border-radius: 999px;
  font-size: 0;
  border: 1px solid rgba(148, 163, 184, 0.5);
  display: flex;
  align-items: center;

  .search-icon {
    position: absolute;
    left: 14px;
    width: 16px;
    opacity: 0.9;
  }

  input {
    width: 100%;
    height: 100%;
    border: none;
    outline: none;
    color: #e5e7eb;
    background: transparent;
    font-size: 14px;
  }

  input::placeholder {
    color: #6b7280;
  }
}

.right-view {
  padding-left: 36px;
  display: flex;
  flex-direction: row;
  gap: 16px;
  align-items: center;
  margin-left: auto;

  .admin-link {
    color: #e5e7eb;
    font-size: 13px;
    opacity: 0.8;
  }

  .admin-link:hover {
    opacity: 1;
  }

  .username {
    height: 32px;
    line-height: 32px;
    text-align: center;
    color: #e5e7eb;
  }

  button {
    outline: none;
    border: none;
    cursor: pointer;
  }

  img {
    cursor: pointer;
  }

  .right-icon {
    position: relative;
    width: 24px;
    margin: 4px 0 0 4px;
    cursor: pointer;
    display: inline-block;
    font-size: 0;
    filter: drop-shadow(0 0 8px rgba(15, 23, 42, 0.6));

    span {
      position: absolute;
      right: -15px;
      top: -3px;
      font-size: 12px;
      color: #fff;
      background: #f97316;
      border-radius: 999px;
      padding: 0 4px;
      height: 16px;
      line-height: 16px;
      font-weight: 600;
      min-width: 20px;
      text-align: center;
    }

    .msg-point {
      position: absolute;
      right: -4px;
      top: 0;
      min-width: 8px;
      width: 8px;
      height: 8px;
      background: #f97316;
      border-radius: 50%;
    }
  }

  .bell-icon {
    width: 26px;
    height: 26px;
    /* 反转+提亮，让铃铛在深色背景上更清晰 */
    filter: invert(1) brightness(1.8) contrast(1.4) drop-shadow(0 0 6px rgba(15, 23, 42, 0.8));
  }

  .email-icon {
    .email-icon-img {
      width: 24px;
      height: 24px;
      /* 反转+提亮，让邮箱图标在深色背景上更清晰 */
      filter: invert(1) brightness(1.8) contrast(1.4) drop-shadow(0 0 6px rgba(15, 23, 42, 0.8));
    }

    .email-point {
      position: absolute;
      right: -4px;
      top: 0;
      min-width: 8px;
      width: 8px;
      height: 8px;
      background: #ff4d4f;
      border-radius: 50%;
      border: 2px solid #1f2933;
    }
  }

  .self-img {
    width: 32px;
    height: 32px;
    border-radius: 999px;
    vertical-align: middle;
    cursor: pointer;
    box-shadow: 0 0 0 2px rgba(148, 163, 184, 0.6);
  }

  .btn {
    background: linear-gradient(135deg, #f97316 0%, #ec4899 100%);
    font-size: 14px;
    color: #fff;
    border-radius: 999px;
    text-align: center;
    width: 76px;
    height: 32px;
    line-height: 32px;
    vertical-align: middle;
    margin-left: 32px;
  }
}

.content-list {
  flex: 1;

  .list-title {
    color: #152844;
    font-weight: 600;
    font-size: 18px;
    //line-height: 24px;
    height: 48px;
    margin-bottom: 4px;
    border-bottom: 1px solid #cedce4;
  }
}

.notification-item {
  padding-top: 16px;

  .avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    margin-right: 8px;
  }

  .content-box {
    -webkit-box-flex: 1;
    -ms-flex: 1;
    flex: 1;
    border-bottom: 1px dashed #e9e9e9;
    padding: 4px 0 16px;
  }

  .header {
    margin-bottom: 12px;
  }

  .title-txt {
    color: #315c9e;
    font-weight: 500;
    font-size: 14px;
  }

  .time {
    color: #a1adc5;
    font-size: 14px;
  }

  .head-text {
    color: #152844;
    font-weight: 500;
    font-size: 14px;
    line-height: 22px;

    .name {
      margin-right: 8px;
    }
  }

  .content {
    margin-top: 4px;
    color: #484848;
    font-size: 14px;
    line-height: 22px;
  }

}

</style>
