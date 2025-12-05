<template>
  <div class="mine-infos-view">
    <div class="info-box flex-view">
      <div class="avatar-wrapper" @click="goToUserProfile">
        <img :src="userAvatar" class="avatar-img">
      </div>
      <div class="name-box">
        <h2 class="nick">{{ $store.state.user.username }}</h2>
        <div class="age">
          <span v-if="bookAge">{{bookAge}}</span>
          <span class="give-point"></span>
        </div>
      </div>
    </div>
    <div class="counts-view">
      <div class="counts flex-view">
        <div class="fans-box flex-item" @click="clickMenu('collectBookView')">
          <div class="text">收藏</div>
          <div class="num">{{collectCount}}</div>
        </div>
        <div class="split-line">
        </div>
        <div class="follow-box flex-item" @click="clickMenu('wishBookView')">
          <div class="text">心愿单</div>
          <div class="num">{{wishCount}}</div>
        </div>
<!--        <div class="split-line">-->
<!--        </div>-->
<!--        <div class="points-box flex-item">-->
<!--          <div class="text">积分</div>-->
<!--          <div class="num">0</div>-->
<!--        </div>-->
      </div>
    </div>
    <div class="order-box">
      <div class="title">借阅中心</div>
      <div class="list">
        <div class="mine-item flex-view" @click="clickMenu('borrowView')">
          <img src="@/assets/images/order-icon.svg">
          <span>我的借阅</span>
        </div>
<!--        <div class="mine-item flex-view" @click="clickMenu('orderView')">-->
<!--          <img src="@/assets/order-icon.svg">-->
<!--          <span>我的订单</span>-->
<!--        </div>-->
        <div class="mine-item flex-view" @click="clickMenu('commentView')">
          <img src="@/assets/images/order-book-icon.svg">
          <span>消息通知</span>
        </div>
<!--        <div class="mine-item flex-view" @click="clickMenu('addressView')">-->
<!--          <img src="@/assets/images/order-address-icon.svg">-->
<!--          <span>地址管理</span>-->
<!--        </div>-->
        <div class="mine-item flex-view" @click="clickMenu('scoreView')">
          <img src="@/assets/images/order-point-icon.svg">
          <span>我的积分</span>
        </div>
        <div class="mine-item flex-view" @click="clickMenu('rechargeRecordView')">
          <img src="@/assets/images/order-icon.svg">
          <span>充值记录</span>
        </div>
      </div>
    </div>
    <div class="setting-box">
      <div class="title">个人设置</div>
      <div class="list">
        <div class="mine-item flex-view" @click="clickMenu('userInfoEditView')">
          <img src="@/assets/images/setting-icon.svg" alt="编辑资料">
          <span>编辑资料</span>
        </div>
        <div class="mine-item flex-view" @click="clickMenu('securityView')">
          <img src="@/assets/images/setting-safe-icon.svg" alt="账号安全">
          <span>账号安全</span>
        </div>
<!--        <div class="mine-item flex-view" @click="clickMenu('pushView')">-->
<!--          <img src="@/assets/images/setting-push-icon.svg" alt="推送设置">-->
<!--          <span>推送设置</span>-->
<!--        </div>-->
        <div class="mine-item flex-view" @click="clickMenu('messageView')">
          <img src="@/assets/images/setting-msg-icon.svg" alt="站内通知">
          <span>站内通知</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import {getCollectBookListApi, getWishBookListApi} from '@/api/index/book'
import {infoApi} from '@/api/index/user'

export default {
  name: 'MineInfosView',
  data () {
    return {
      collectCount: 0,
      wishCount: 0,
      userAvatar: require('@/assets/images/avatar.jpg'),
      bookAge: ''  // 书龄
    }
  },
  mounted () {
    this.getCollectBookList()
    this.getWishBookList()
    this.getUserAvatar()
    // 监听头像更新事件
    this.$root.$on('update-user-avatar', this.getUserAvatar)
    // 监听收藏数量更新事件
    this.$root.$on('update-collect-count', this.getCollectBookList)
    // 监听心愿单数量更新事件
    this.$root.$on('update-wish-count', this.getWishBookList)
  },
  beforeDestroy () {
    // 移除事件监听
    this.$root.$off('update-user-avatar', this.getUserAvatar)
    this.$root.$off('update-collect-count', this.getCollectBookList)
    this.$root.$off('update-wish-count', this.getWishBookList)
  },
  methods: {
    getUserAvatar () {
      if (this.$store.state.user.userId) {
        infoApi({id: this.$store.state.user.userId}).then(res => {
          if (res.data.avatar) {
            this.userAvatar = this.$BASE_URL + res.data.avatar
          }
          // 计算书龄
          if (res.data.create_time) {
            this.bookAge = this.calculateBookAge(res.data.create_time)
          }
        }).catch(err => {
          console.log(err)
        })
      }
    },
    calculateBookAge (createTime) {
      // 计算书龄（从注册时间到现在）
      if (!createTime) {
        return ''
      }
      
      const now = new Date()
      const createDate = new Date(createTime)
      const diffTime = now - createDate
      const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))
      
      if (diffDays < 0) {
        return '刚刚注册'
      }
      
      if (diffDays === 0) {
        return '今天注册'
      }
      
      if (diffDays < 30) {
        return `书龄 ${diffDays} 天`
      }
      
      const diffMonths = Math.floor(diffDays / 30)
      if (diffMonths < 12) {
        return `书龄 ${diffMonths} 个月`
      }
      
      const years = Math.floor(diffMonths / 12)
      const months = diffMonths % 12
      
      if (months === 0) {
        return `书龄 ${years} 年`
      } else {
        return `书龄 ${years} 年 ${months} 个月`
      }
    },
    clickMenu (name) {
      this.$router.push({name: name})
    },
    goToUserProfile () {
      // 跳转到个人主页
      const userId = this.$store.state.user.userId
      if (userId) {
        this.$router.push({name: 'userProfile', query: {id: userId}})
      }
    },
    getCollectBookList () {
      let username = this.$store.state.user.username
      getCollectBookListApi({username: username}).then(res => {
        this.collectCount = res.data.length
      }).catch(err => {
        console.log(err.msg)
      })
    },
    getWishBookList () {
      let username = this.$store.state.user.username
      getWishBookListApi({username: username}).then(res => {
        this.wishCount = res.data.length
      }).catch(err => {
        console.log(err.msg)
      })
    }
  }
}
</script>

<style scoped lang="less">
.flex-view {
  display: flex;
}

.mine-infos-view {
  width: 260px;
  margin-right: 20px;
  border-radius: 20px;
  height: fit-content;
  background: radial-gradient(circle at top left, rgba(56, 189, 248, 0.18), transparent 55%),
  radial-gradient(circle at bottom right, rgba(15, 23, 42, 0.95), #020617);
  box-shadow: 0 24px 50px rgba(15, 23, 42, 0.85);

  .info-box {
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;
    padding: 20px 20px 4px;
    overflow: hidden;
  }

  .avatar-wrapper {
    width: 56px;
    height: 56px;
    border-radius: 999px;
    padding: 3px;
    background: conic-gradient(from 180deg, #38bdf8, #f97316, #ec4899, #38bdf8);
    box-shadow: 0 0 18px rgba(56, 189, 248, 0.55);
    margin-right: 16px;
    cursor: pointer;
    transition: transform 0.2s, box-shadow 0.2s;
    
    &:hover {
      transform: scale(1.05);
      box-shadow: 0 0 24px rgba(56, 189, 248, 0.75);
    }
  }

  .avatar-img {
    width: 50px;
    height: 50px;
    border-radius: 999px;
    display: block;
  }

  .name-box {
    -webkit-box-flex: 1;
    -ms-flex: 1;
    flex: 1;
    overflow: hidden;

    .nick {
      color: #f9fafb;
      font-weight: 600;
      font-size: 18px;
      line-height: 24px;
      height: 24px;
      text-overflow: ellipsis;
      white-space: nowrap;
      margin: 0;
      overflow: hidden;
    }

    .age {
      font-size: 12px;
      color: #9ca3af;
      height: 16px;
      line-height: 16px;
      margin-top: 8px;
    }

    .give-point {
      color: #4684e2;
      cursor: pointer;
      float: right;
    }
  }

  .counts-view {
    border: none;
    padding: 12px 18px 4px;
  }

  .counts {
    margin-top: 12px;
    text-align: center;
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;

    .flex-item {
      -webkit-box-flex: 1;
      -ms-flex: 1;
      flex: 1;
      cursor: pointer;
    }

    .text {
      height: 16px;
      line-height: 16px;
      color: #9ca3af;
    }

    .num {
      height: 18px;
      line-height: 18px;
      color: #f9fafb;
      font-weight: 600;
      font-size: 14px;
      margin-top: 4px;
    }

    .split-line {
      width: 1px;
      height: 24px;
      background: rgba(148, 163, 184, 0.6);
    }
  }

  .intro-box {
    border-top: 1px solid rgba(148, 163, 184, 0.4);
    padding: 16px;

    .title {
      color: #9ca3af;
      font-size: 12px;
      line-height: 16px;
    }

    .intro-content {
      color: #e5e7eb;
      font-size: 14px;
      line-height: 20px;
      overflow: hidden;
      text-overflow: ellipsis;
      margin: 8px 0;
    }
  }

  .create-box {
    cursor: pointer;
    border-top: 1px solid rgba(148, 163, 184, 0.4);
    padding: 16px;

    .title {
      position: relative;
      color: #e5e7eb;
      font-weight: 600;
      font-size: 14px;
      line-height: 18px;
      height: 18px;
    }

    .counts {
      margin-top: 12px;
      text-align: center;
      -webkit-box-align: center;
      -ms-flex-align: center;
      align-items: center;

      .flex-item {
        -webkit-box-flex: 1;
        -ms-flex: 1;
        flex: 1;
        cursor: pointer;
      }

      .split-line {
        width: 1px;
        height: 24px;
        background: rgba(148, 163, 184, 0.6);
      }
    }
  }

  .order-box {
    border-top: 1px solid rgba(148, 163, 184, 0.4);
    padding: 8px 16px 16px;

    .title {
      color: #e5e7eb;
      font-weight: 600;
      font-size: 14px;
      line-height: 18px;
      height: 18px;
      margin-bottom: 8px;
    }

    .list {
      padding-left: 16px;

      .mine-item {
        border-top: 1px dashed rgba(148, 163, 184, 0.4);
        cursor: pointer;
        height: 48px;
        -webkit-box-align: center;
        -ms-flex-align: center;
        align-items: center;

        img {
          width: 24px;
          margin-right: 8px;
          height: 24px;
          filter: invert(1) brightness(1.6);
        }

        span {
          color: #e5e7eb;
          font-size: 14px;
        }
      }

      .mine-item:first-child {
        border: none;
      }
    }
  }

  .setting-box {
    border-top: 1px solid rgba(148, 163, 184, 0.4);
    padding: 14px 16px 18px;

    .title {
      color: #e5e7eb;
      font-weight: 600;
      font-size: 14px;
      line-height: 18px;
      height: 18px;
      margin-bottom: 8px;
    }

    .list {
      padding-left: 16px;
    }

    .mine-item {
      border-top: 1px dashed rgba(148, 163, 184, 0.4);
      cursor: pointer;
      height: 48px;
      -webkit-box-align: center;
      -ms-flex-align: center;
      align-items: center;

      img {
        width: 24px;
        margin-right: 8px;
        height: 24px;
        filter: invert(1) brightness(1.6);
      }

      span {
        color: #e5e7eb;
        font-size: 14px;
      }
    }

    .mine-item:first-child {
      border: none;
    }
  }
}
</style>
