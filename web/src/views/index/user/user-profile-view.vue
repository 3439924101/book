<template>
  <div class="user-profile-view">
    <a-spin :spinning="loading" style="min-height: 200px;">
      <div v-if="userData" class="profile-content">
        <!-- 用户基本信息 -->
        <div class="user-info-section">
          <div class="avatar-wrapper">
            <img :src="getAvatarUrl(userData.user.avatar)" class="avatar-img">
          </div>
          <div class="user-details">
            <h2 class="username">{{ userData.user.username || '未填写' }}</h2>
            <div class="user-meta">
              <div class="meta-item">
                <span class="label">邮箱：</span>
                <span class="value">{{ userData.user.email || '未填写' }}</span>
              </div>
              <div class="meta-item">
                <span class="label">手机号：</span>
                <span class="value">{{ userData.user.mobile || '未填写' }}</span>
              </div>
              <div class="meta-item">
                <span class="label">书龄：</span>
                <span class="value">{{ userData.user.book_age || '未知' }}</span>
              </div>
              <div class="meta-item">
                <span class="label">个人简介：</span>
                <span class="value">{{ userData.user.description || '未填写' }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 借阅记录 -->
        <!-- 如果用户开启了隐私设置且不是本人，显示私密提示 -->
        <div v-if="userData.is_private && !isSelf" class="private-notice">
          <div class="empty-state">
            <p class="private-text">该用户是私密用户</p>
            <p class="private-desc">该用户已开启隐私设置，无法查看其借阅、收藏和心愿单信息</p>
          </div>
        </div>
        <a-tabs v-else default-active-key="1" @change="onTabChange">
          <a-tab-pane key="1" :tab="`在借 (${userData.borrowing_books.length})`">
            <div class="book-list" v-if="userData.borrowing_books.length > 0">
              <div class="book-item" v-for="item in userData.borrowing_books" :key="item.id" @click="handleBookDetail(item.book)">
                <img :src="getCoverUrl(item.cover)" class="book-cover">
                <div class="book-info">
                  <h3 class="book-title">{{ item.title }}</h3>
                  <p class="book-meta">借阅时间：{{ item.borrow_time }}</p>
                  <p class="book-meta">到期时间：{{ item.expect_time }}</p>
                  <p class="book-meta" v-if="item.book_location">摆放位置：{{ item.book_location }}</p>
                </div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <p>暂无在借图书</p>
            </div>
          </a-tab-pane>
          <a-tab-pane key="2" :tab="`已还 (${userData.returned_books.length})`">
            <div class="book-list" v-if="userData.returned_books.length > 0">
              <div class="book-item" v-for="item in userData.returned_books" :key="item.id" @click="handleBookDetail(item.book)">
                <img :src="getCoverUrl(item.cover)" class="book-cover">
                <div class="book-info">
                  <h3 class="book-title">{{ item.title }}</h3>
                  <p class="book-meta">借阅时间：{{ item.borrow_time }}</p>
                  <p class="book-meta">归还时间：{{ item.return_time }}</p>
                </div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <p>暂无已还图书</p>
            </div>
          </a-tab-pane>
          <a-tab-pane key="3" :tab="`收藏 (${userData.collected_books.length})`">
            <div class="book-list" v-if="userData.collected_books.length > 0">
              <div class="book-item" v-for="item in userData.collected_books" :key="item.id" @click="handleBookDetail(item.id)">
                <img :src="getCoverUrl(item.cover)" class="book-cover">
                <div class="book-info">
                  <h3 class="book-title">{{ item.title }}</h3>
                  <p class="book-meta" v-if="item.author">{{ item.author }}（作者）</p>
                </div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <p>暂无收藏图书</p>
            </div>
          </a-tab-pane>
          <a-tab-pane key="4" :tab="`心愿单 (${userData.wish_books.length})`">
            <div class="book-list" v-if="userData.wish_books.length > 0">
              <div class="book-item" v-for="item in userData.wish_books" :key="item.id" @click="handleBookDetail(item.id)">
                <img :src="getCoverUrl(item.cover)" class="book-cover">
                <div class="book-info">
                  <h3 class="book-title">{{ item.title }}</h3>
                  <p class="book-meta" v-if="item.author">{{ item.author }}（作者）</p>
                </div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <p>暂无心愿单图书</p>
            </div>
          </a-tab-pane>
        </a-tabs>
      </div>
      <div v-else class="empty-state">
        <p>用户不存在</p>
      </div>
    </a-spin>
  </div>
</template>

<script>
import {getUserProfileApi} from '@/api/index/user'

export default {
  name: 'UserProfileView',
  data () {
    return {
      loading: false,
      userData: null
    }
  },
  computed: {
    // 判断是否是本人查看
    isSelf () {
      if (!this.userData || !this.userData.user) {
        return false
      }
      const currentUserId = this.$store.state.user.userId
      const profileUserId = this.userData.user.id
      return currentUserId && profileUserId && parseInt(currentUserId) === parseInt(profileUserId)
    }
  },
  mounted () {
    this.getUserProfile()
  },
  methods: {
    getUserProfile () {
      const userId = this.$route.query.id
      if (!userId) {
        this.$message.error('用户ID不能为空')
        return
      }
      this.loading = true
      getUserProfileApi({id: userId}).then(res => {
        this.userData = res.data
        this.loading = false
      }).catch(err => {
        this.$message.error(err.msg || '获取用户信息失败')
        this.loading = false
      })
    },
    getAvatarUrl (avatar) {
      if (avatar) {
        return this.$BASE_URL + avatar
      }
      return require('@/assets/images/avatar.jpg')
    },
    getCoverUrl (cover) {
      if (cover) {
        // cover可能是字符串路径或对象
        const coverPath = typeof cover === 'string' ? cover : (cover.name || cover)
        if (coverPath) {
          return this.$BASE_URL + coverPath
        }
      }
      return require('@/assets/images/avatar.jpg') // 使用默认头像作为占位符
    },
    handleBookDetail (bookId) {
      const text = this.$router.resolve({name: 'detail', query: {id: bookId}})
      window.open(text.href, '_blank')
    },
    onTabChange (key) {
      // Tab切换时不需要额外操作
    }
  }
}
</script>

<style scoped lang="less">
.user-profile-view {
  flex: 1;
  padding: 20px;
}

.profile-content {
  .user-info-section {
    display: flex;
    padding: 20px;
    background: #fff;
    border-radius: 8px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

    .avatar-wrapper {
      margin-right: 24px;

      .avatar-img {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        object-fit: cover;
      }
    }

    .user-details {
      flex: 1;

      .username {
        font-size: 24px;
        font-weight: 600;
        color: #152844;
        margin: 0 0 16px 0;
      }

      .user-meta {
        .meta-item {
          margin-bottom: 12px;
          font-size: 14px;
          line-height: 22px;

          .label {
            color: #5f77a6;
            margin-right: 8px;
          }

          .value {
            color: #152844;
          }
        }
      }
    }
  }

  .book-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 20px;
    padding: 20px 0;

    .book-item {
      cursor: pointer;
      background: #fff;
      border-radius: 8px;
      padding: 12px;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
      transition: transform 0.2s, box-shadow 0.2s;

      &:hover {
        transform: translateY(-4px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
      }

      .book-cover {
        width: 100%;
        height: 240px;
        object-fit: cover;
        border-radius: 4px;
        margin-bottom: 12px;
      }

      .book-info {
        .book-title {
          font-size: 16px;
          font-weight: 600;
          color: #152844;
          margin: 0 0 8px 0;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .book-meta {
          font-size: 12px;
          color: #5f77a6;
          margin: 4px 0;
        }
      }
    }
  }

  .empty-state {
    text-align: center;
    padding: 60px 20px;
    color: #5f77a6;

    p {
      font-size: 14px;
    }
  }

  .private-notice {
    background: #fff;
    border-radius: 8px;
    padding: 20px;
    margin-top: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

    .empty-state {
      padding: 80px 20px;

      .private-text {
        font-size: 18px;
        font-weight: 600;
        color: #152844;
        margin-bottom: 12px;
      }

      .private-desc {
        font-size: 14px;
        color: #5f77a6;
        margin: 0;
      }
    }
  }
}
</style>

