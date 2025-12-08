<template>
  <div class="detail">
    <Header/>

    <div class="detail-content">
      <div class="detail-content-top">
        <div style="position: relative;">
          <div class="book-infos-view">
            <div class="book-infos">
              <div class="book-img-box">
                <img :src="detailData.cover"/>
              </div>
              <div class="book-info-box">
                <div class="book-state">
                  <span class="state hidden-sm">书籍状态</span>
                  <span>可借</span>
                </div>
                <h1 class="book-name">{{ detailData.title }}</h1>
                <div class="authors flex-view">
                  <span>作者：</span>
                  <span class="name">{{ detailData.author }}</span>
                </div>
                <div class="translators flex-view" style="">
                  <span>译者：</span>
                  <span class="name">{{ detailData.translator }}</span>
                </div>
                <div class="translators flex-view" style="">
                  <span>分类：</span>
                  <span class="name">{{ detailData.classification_title }}</span>
                </div>
                <div class="tags-view flex-view">
                  <span class="tags-label">标签：</span>
                  <div class="tags-list">
                    <span 
                      v-if="detailData.tag && detailData.tag.length > 0"
                      v-for="tag in detailData.tag" 
                      :key="tag.id" 
                      class="tag-item"
                    >
                      {{ tag.title }}
                    </span>
                    <span v-else class="tags-empty">暂无标签</span>
                  </div>
                </div>
              </div>
            </div>
            <div class="book-counts hidden-sm">
              <div class="count-item flex-view pointer" @click="addToWish()" :class="{'active': detailData.is_in_wishlist}">
                <div class="count-img">
                  <img src="@/assets/images/want-read-hover.svg">
                </div>
                <div class="count-box flex-view">
                  <div class="count-text-box">
                    <span class="count-title">{{ detailData.is_in_wishlist ? '取消心愿单' : '加入心愿单' }}</span>
                  </div>
                  <div class="count-num-box">
                    <span class="num-text">{{ detailData.wish_count }}</span>
                  </div>
                </div>
              </div>
              <div class="count-item flex-view pointer" @click="collect()" :class="{'active': detailData.is_collected}">
                <div class="count-img">
                  <img src="@/assets/images/recommend-hover.svg">
                </div>
                <div class="count-box flex-view">
                  <div class="count-text-box">
                    <span class="count-title">{{ detailData.is_collected ? '取消收藏' : '收藏' }}</span>
                  </div>
                  <div class="count-num-box">
                    <span class="num-text">{{ detailData.collect_count }}</span>
                  </div>
                </div>
              </div>
              <!--              <div class="count-item flex-view">-->
              <!--                <div class="count-img">-->
              <!--                  <img src="@/assets/read-online-icon.svg">-->
              <!--                </div>-->
              <!--                <div class="count-box flex-view">-->
              <!--                  <div class="count-text-box">-->
              <!--                    <span class="count-title">次数</span>-->
              <!--                  </div>-->
              <!--                  <div class="count-num-box">-->
              <!--                    <span class="num-text">120</span>-->
              <!--                  </div>-->
              <!--                </div>-->
              <!--              </div>-->
              <div class="count-item flex-view" @click="share()">
                <div class="count-img">
                  <img src="@/assets/images/share-icon.svg">
                </div>
                <div class="count-box flex-view">
                  <div class="count-text-box">
                    <span class="count-title">分享</span>
                  </div>
                  <div class="count-num-box">
                    <span class="num-text"></span>
                    <img src="@/assets/images/wb-share.svg" class="mg-l">
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div data-v-04e3a7b4="" class="buy-way hidden-sm">
            <div class="title">借阅区域</div>
            <div class="flex-view">
              <div class="buy-way-item" style="">
                <div class="name">
                  <span>库存：{{detailData.repertory}}</span>
                </div>
                <div v-if="detailData.price !== undefined && detailData.price !== null" class="points-info">
                  <span class="points-label">借阅需要：</span>
                  <span class="points-value" :class="{ 'free': getBorrowPoints() === 0, 'insufficient': userScore < getBorrowPoints() }">
                    {{getBorrowPoints() === 0 ? '免费' : getBorrowPoints() + ' 积分' + (getBorrowPoints() > 0 ? '（' + detailData.price + '元）' : '')}}
                  </span>
                </div>
                <div v-if="$store.state.user.userId" class="user-points-info">
                  <span class="points-label">我的积分：</span>
                  <span class="points-value">{{userScore}}</span>
                </div>
                <div class="price">
                  <!--                  <span  class="price-text">¥ 34.9</span>-->
                  <!---->
                  <button 
                    v-if="detailData"
                    class="buy-btn" 
                    :disabled="isInsufficientPoints"
                    @click="handleBorrowClick(detailData)"
                  >
                    <img src="@/assets/images/add.svg" />
                    <span>借阅</span>
                  </button>
                  <button v-else class="buy-btn" disabled>
                    <img src="@/assets/images/add.svg" />
                    <span>借阅</span>
                  </button>
                </div>
              </div>
              <!--              <div  class="buy-way-item" style="">-->
              <!--                <div  class="name">-->
              <!--                  <span >电子书</span>-->
              <!--                </div>-->
              <!--                <div  class="price">-->
              <!--                  <span  class="price-text">¥ 34.9</span>-->
              <!--                  &lt;!&ndash;&ndash;&gt;-->
              <!--                  <button  class="buy-btn">-->
              <!--                    <img  src="@/assets/add.svg">-->
              <!--                    <span >购书袋</span>-->
              <!--                  </button>-->
              <!--                </div>-->
              <!--              </div>-->
            </div>
          </div>
        </div>
      </div>
      <div class="detail-content-bottom">
        <div class="book-content-view flex-view">
          <div class="main-content">
            <div class="order-view main-tab">
          <span class="tab"
                :class="selectTabIndex===index? 'tab-select':''"
                v-for="(item,index) in tabData"
                :key="index"
                @click="selectTab(index)">
            {{ item }}
          </span>
              <span :style="{left: tabUnderLeft + 'px'}" class="tab-underline"></span>
            </div>

            <!--简介-->
            <div class="book-intro" :class="selectTabIndex <= 0? '':'hide'">
              <p class="text" style="">{{ detailData.description }}</p>
            </div>

            <!--评论-->
            <div class="book-comment" :class="selectTabIndex > 0? '':'hide'">
              <div class="title">发表新的评论</div>
              <div class="publish flex-view">
                <img :src="currentUserAvatar" class="mine-img">
                <input placeholder="说点什么..." class="content-input" ref="comment">
                <button class="send-btn" @click="sendComment()">发送</button>
              </div>
              <div class="tab-view flex-view">
                <div class="count-text">共有{{ totalCommentCount }}条评论</div>
                <div class="tab-box flex-view" v-if="commentData.length > 0">
                  <span :class="sortIndex === 0? 'tab-select': ''" @click="sortCommentList('recent')">最新</span>
                  <div class="line"></div>
                  <span :class="sortIndex === 1? 'tab-select': ''" @click="sortCommentList('hot')">热门</span>
                </div>
              </div>
              <div class="comments-list">
                <div class="comment-item" v-for="item in commentData" :key="item.id">
                  <div class="flex-item flex-view">
                    <img :src="getAvatarUrl(item.user_avatar)" class="avator" @click="handleUserProfile(item.user)">
                    <div class="person">
                      <div class="name" @click="handleUserProfile(item.user)">{{ item.username }}</div>
                      <div class="time">{{ item.comment_time }}</div>
                    </div>
                    <div class="float-right">
                      <span v-if="isMyComment(item)" @click="deleteComment(item.id)" class="delete-btn">删除</span>
                      <span @click="startReply(item)">回复</span>
                      <span 
                        @click="like(item.id)" 
                        :class="{'liked': item.is_liked}"
                        class="like-btn"
                      >
                        {{ item.is_liked ? '取消推荐' : '推荐' }}
                      </span>
                      <span class="num">{{ item.like_count }}</span>
                    </div>
                  </div>
                  <p class="comment-content" :class="{'has-replies': item.replies && item.replies.length > 0}">{{ item.content }}</p>
                  
                  <!-- 回复列表 -->
                  <div class="replies-list" v-if="item.replies && item.replies.length > 0">
                    <div class="replies-toggle">
                      <span @click="toggleReplies(item.id)" class="toggle-btn">
                        {{ expandedReplies.has(item.id) ? '收起' : `展开 ${getTotalRepliesCount(item)} 条回复` }}
                      </span>
                    </div>
                    <div v-show="expandedReplies.has(item.id)">
                      <reply-item
                        v-for="reply in item.replies"
                        :key="reply.id"
                        :reply="reply"
                        :parent-comment="item"
                        :get-avatar-url="getAvatarUrl"
                        :handle-user-profile="handleUserProfile"
                        :on-reply="startReplyToReply"
                        :on-like="like"
                        :current-user-id="currentUserId"
                        :on-delete="deleteComment"
                        :show-toggle="false"
                      />
                    </div>
                  </div>
                  
                  <!-- 回复输入框 -->
                  <div class="reply-input-box" v-if="replyingTo === item.id">
                    <div class="publish flex-view">
                      <img :src="currentUserAvatar" class="mine-img">
                      <input 
                        :placeholder="replyPlaceholder" 
                        class="content-input" 
                        v-model="replyText"
                        @keyup.enter="sendReply(item.id)"
                        :ref="'replyInput' + item.id"
                      >
                      <button class="send-btn" @click="sendReply(item.id)">发送</button>
                      <button class="cancel-btn" @click="cancelReply">取消</button>
                    </div>
                  </div>
                </div>
                <div class="infinite-loading-container">
                  <div class="infinite-status-prompt" style="">
                    <div slot="no-results" class="no-results">
                      <div></div>
                      <p>没有更多了</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

          </div>
          <div class="recommend" style="">
            <div class="title">热门推荐</div>
            <div class="books">
              <div class="book-item book-item" v-for="item in recommendData" @click="handleDetail(item)">
                <div class="img-view">
                  <img :src="item.cover">
                </div>
                <div class="info-view">
                  <h3 class="book-name">{{ item.title }}</h3>
                  <p class="authors" v-if="item.author">{{ item.author }}（作者）</p>
                  <p class="translators" v-if="item.translator">{{ item.translator }}（译者）</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <Footer/>
  </div>
</template>
<script>
import Header from '@/views/index/components/header'
import Footer from '@/views/index/components/footer'
import ReplyItem from '@/views/index/components/reply-item'
import {
  detailApi,
  addWishUserApi,
  listApi as listBookList,
  addCollectUserApi
} from '@/api/index/book'
import {listApi as listCommentListApi, createApi as createCommentApi, likeApi, deleteApi as deleteCommentApi} from '@/api/index/comment'
import {createApi} from '@/api/index/borrow'
import {infoApi} from '@/api/index/user'

export default {
  components: {
    Footer,
    Header,
    ReplyItem
  },
  data () {
    return {
      bookId: '',
      detailData: undefined,
      tabUnderLeft: 6,
      tabData: ['简介', '评论'],
      selectTabIndex: 0,
      commentData: [],
      recommendData: [],
      sortIndex: 0,
      order: 'recent', // 默认排序最新
      userScore: 0,
      currentUserAvatar: require('@/assets/images/avatar.jpg'),
      replyingTo: null, // 当前正在回复的评论ID
      replyText: '', // 回复内容
      replyParentId: null, // 回复的父评论ID（用于嵌套回复）
      expandedReplies: new Set(), // 展开的回复列表（存储主评论ID）
      currentUserId: null, // 当前登录用户ID
      isFirstLoad: false // 是否是首次加载
    }
  },
  mounted () {
    this.bookId = this.$route.query.id.trim()
    this.currentUserId = this.$store.state.user.userId
    this.getBookDetail()
    this.getRecommendBook()
    // 首次加载时，标记为首次加载
    this.isFirstLoad = true
    this.getCommentList()
    this.getUserInfo()
  },
  computed: {
    isInsufficientPoints () {
      if (!this.detailData || !this.detailData.price) {
        return false
      }
      const borrowPoints = this.getBorrowPoints()
      return borrowPoints > 0 && this.userScore < borrowPoints
    },
    replyPlaceholder () {
      if (this.replyParentId) {
        return '回复这条评论...'
      }
      return '回复这条评论...'
    },
    totalCommentCount () {
      // 统计所有评论数量（包括第一层评论和所有回复）
      if (!this.commentData || this.commentData.length === 0) {
        return 0
      }
      let count = 0
      this.commentData.forEach(comment => {
        count += 1  // 第一层评论
        if (comment.replies && comment.replies.length > 0) {
          count += this.getTotalRepliesCount(comment)  // 所有回复
        }
      })
      return count
    }
  },
  methods: {
    getBorrowPoints () {
      // price字段存储的是价格（元），1元=10积分
      if (!this.detailData || !this.detailData.price) {
        return 0
      }
      try {
        const priceValue = parseFloat(this.detailData.price) || 0
        return Math.floor(priceValue * 10)  // 价格转积分：1元=10积分
      } catch (e) {
        return 0
      }
    },
    selectTab (index) {
      this.selectTabIndex = index
      console.log(this.selectTabIndex)
      this.tabUnderLeft = 6 + 58 * index
    },
    getBookDetail () {
      let username = this.$store.state.user.username
      let params = {id: this.bookId}
      if (username) {
        params.username = username
      }
      detailApi(params).then(res => {
        this.detailData = res.data
        this.detailData.cover = this.$BASE_URL + this.detailData.cover
        // 确保状态字段存在
        if (this.detailData.is_in_wishlist === undefined) {
          this.detailData.is_in_wishlist = false
        }
        if (this.detailData.is_collected === undefined) {
          this.detailData.is_collected = false
        }
      }).catch(err => {
        this.$message.error('获取详情失败')
      })
    },
    addToWish () {
      let username = this.$store.state.user.username
      if (username) {
        addWishUserApi({bookId: this.bookId, username: username}).then(res => {
          // 保留原有的cover路径
          const oldCover = this.detailData ? this.detailData.cover : null
          this.detailData = res.data
          this.detailData.cover = oldCover || this.$BASE_URL + this.detailData.cover
          // 确保状态字段存在
          if (res.data.is_in_wishlist !== undefined) {
            this.detailData.is_in_wishlist = res.data.is_in_wishlist
          }
          if (res.data.is_collected !== undefined) {
            this.detailData.is_collected = res.data.is_collected
          }
          this.$message.success(res.msg || '操作成功')
          // 通知左侧边栏更新心愿单数量
          this.$root.$emit('update-wish-count')
        }).catch(err => {
          if (err.response && err.response.data && err.response.data.msg) {
            this.$message.error(err.response.data.msg)
          } else {
            this.$message.error('操作失败')
          }
        })
      } else {
        this.$message.warn('请先登录')
      }
    },
    collect () {
      let username = this.$store.state.user.username
      if (username) {
        addCollectUserApi({bookId: this.bookId, username: username}).then(res => {
          // 保留原有的cover路径
          const oldCover = this.detailData ? this.detailData.cover : null
          this.detailData = res.data
          this.detailData.cover = oldCover || this.$BASE_URL + this.detailData.cover
          // 确保状态字段存在
          if (res.data.is_collected !== undefined) {
            this.detailData.is_collected = res.data.is_collected
          }
          if (res.data.is_in_wishlist !== undefined) {
            this.detailData.is_in_wishlist = res.data.is_in_wishlist
          }
          this.$message.success(res.msg || '操作成功')
          // 通知左侧边栏更新收藏数量
          this.$root.$emit('update-collect-count')
        }).catch(err => {
          if (err.response && err.response.data && err.response.data.msg) {
            this.$message.error(err.response.data.msg)
          } else {
            this.$message.error('操作失败')
          }
        })
      } else {
        this.$message.warn('请先登录')
      }
    },
    share () {
      let content = '分享一个非常好玩的网站 ' + window.location.href
      let shareHref = 'http://service.weibo.com/share/share.php?title=' + content
      window.open(shareHref)
    },
    getUserInfo () {
      const userId = this.$store.state.user.userId
      if (userId) {
        infoApi({id: userId}).then(res => {
          if (res.data) {
            this.userScore = res.data.score || 0
            // 更新当前用户头像
            if (res.data.avatar) {
              this.currentUserAvatar = this.$BASE_URL + res.data.avatar
            } else {
              this.currentUserAvatar = require('@/assets/images/avatar.jpg')
            }
          }
        }).catch(err => {
          console.log(err)
        })
      }
    },
    getAvatarUrl (avatar) {
      if (avatar && typeof avatar === 'string' && avatar.trim() !== '') {
        // 如果路径已经包含 /upload/，直接使用；否则添加
        let avatarPath = avatar.trim()
        if (!avatarPath.startsWith('/')) {
          avatarPath = '/' + avatarPath
        }
        return this.$BASE_URL + avatarPath
      }
      return require('@/assets/images/avatar.jpg')
    },
    getBorrowConfirmTitle () {
      if (!this.detailData) {
        return '确定借阅？'
      }
      const borrowPoints = this.getBorrowPoints()
      if (borrowPoints === 0) {
        return '确定借阅？'
      }
      const priceText = this.detailData.price ? `（价格：${this.detailData.price}元）` : ''
      return `确认借阅《${this.detailData.title}》？将消耗 ${borrowPoints} 积分${priceText}`
    },
    handleBorrowClick (detailData) {
      const that = this
      const borrowPoints = this.getBorrowPoints()
      const priceText = detailData.price ? `（价格：${detailData.price}元）` : ''
      const confirmTitle = borrowPoints === 0 ? '确定借阅？' : `确认借阅《${detailData.title}》？将消耗 ${borrowPoints} 积分${priceText}`
      
      this.$confirm({
        title: '确认借阅',
        content: confirmTitle,
        onOk () {
          that.handleBorrow(detailData)
        }
      })
    },
    handleBorrow (detailData) {
      console.log(detailData)
      const userId = this.$store.state.user.userId
      if (!userId) {
        this.$message.warn('请先登录')
        return
      }
      
      // 检查积分（price字段转积分：1元=10积分）
      const borrowPoints = this.getBorrowPoints()
      if (borrowPoints > 0 && this.userScore < borrowPoints) {
        const priceText = detailData.price ? `（价格：${detailData.price}元）` : ''
        this.$message.error(`积分不足，借阅该图书需要 ${borrowPoints} 积分${priceText}，当前积分：${this.userScore}`)
        const that = this
        this.$confirm({
          title: '积分不足',
          content: '是否前往充值页面？',
          onOk () {
            that.$router.push({name: 'scoreView'})
          }
        })
        return
      }
      
      createApi({
        book: detailData.id,
        user: userId
      }).then(res => {
        const pointsMsg = borrowPoints > 0 ? `，已扣除 ${borrowPoints} 积分` : ''
        this.$message.success((res.msg || '借书申请已提交，等待管理员确认') + pointsMsg)
        this.getBookDetail()
        this.getUserInfo() // 刷新用户积分
      }).catch(err => {
        this.$message.error(err.msg || '借阅失败')
      })
    },
    getRecommendBook () {
      // 详情页的"热门推荐"始终使用热门排序，不区分用户登录状态
      listBookList({sort: 'hot'}).then(res => {
        res.data.forEach((item, index) => {
          if (item.cover) {
            item.cover = this.$BASE_URL + item.cover
          }
        })
        console.log(res)
        this.recommendData = res.data.slice(0, 6)
      }).catch(err => {
        console.log(err)
      })
    },
    handleDetail (item) {
      // 跳转新页面
      let text = this.$router.resolve({name: 'detail', query: {id: item.id}})
      window.open(text.href, '_blank')
    },
    sendComment () {
      let text = this.$refs.comment.value.trim()
      console.log(text)
      if (text.length <= 0) {
        return
      }
      this.$refs.comment.value = ''
      let userId = this.$store.state.user.userId
      if (userId) {
        createCommentApi({content: text, book: this.bookId, user: userId}).then(res => {
          this.getCommentList()
        }).catch(err => {
          console.log(err)
        })
      } else {
        this.$message.warn('请先登录！')
        this.$router.push({name: 'login'})
      }
    },
    like (commentId) {
      // 获取当前用户ID
      const userId = this.currentUserId || this.$store.state.user.userId
      
      if (!userId) {
        this.$message.warn('请先登录！')
        return
      }
      
      // 查找评论（包括嵌套回复）
      let comment = this.commentData.find(c => c.id === commentId)
      if (!comment) {
        // 在回复中查找
        for (let c of this.commentData) {
          if (c.replies) {
            comment = c.replies.find(r => r.id === commentId)
            if (comment) break
          }
        }
      }
      
      // 判断当前状态
      const isLiked = comment && comment.is_liked
      
      likeApi({commentId: commentId, userId: userId}).then(res => {
        if (res.code === 0) {
          // 更新本地状态
          if (comment) {
            comment.is_liked = res.data && res.data.is_liked !== undefined ? res.data.is_liked : !isLiked
            if (comment.is_liked) {
              comment.like_count = (comment.like_count || 0) + 1
            } else {
              comment.like_count = Math.max(0, (comment.like_count || 0) - 1)
            }
          }
          
          // 刷新列表以同步数据
          this.getCommentList()
          
          this.$message.success(isLiked ? '已取消推荐' : '推荐成功')
        } else {
          this.$message.error(res.msg || '操作失败')
        }
      }).catch(err => {
        console.log(err)
        this.$message.error('操作失败，请重试')
      })
    },
    getCommentList () {
      // 保存当前展开的状态
      const previousExpanded = new Set(this.expandedReplies)
      
      const userId = this.currentUserId || this.$store.state.user.userId
      listCommentListApi({bookId: this.bookId, order: this.order, userId: userId}).then(res => {
        this.commentData = res.data
        
        // 如果是首次加载，默认折叠所有回复
        if (this.isFirstLoad) {
          this.expandedReplies.clear()
          this.isFirstLoad = false
        } else {
          // 非首次加载，恢复之前展开的状态
          this.expandedReplies = previousExpanded
          // 确保新加载的评论如果有回复，如果之前是展开的，保持展开
          res.data.forEach(comment => {
            if (comment.replies && comment.replies.length > 0) {
              // 如果之前这个评论是展开的，保持展开
              if (previousExpanded.has(comment.id)) {
                this.expandedReplies.add(comment.id)
              }
            }
          })
        }
        
        // 调试：检查头像数据
        console.log('Comment data:', res.data.map(c => ({username: c.username, avatar: c.user_avatar})))
      }).catch(err => {
        console.log(err)
      })
    },
    getTotalRepliesCount (comment) {
      // 递归计算所有回复的总数（包括嵌套回复）
      if (!comment.replies || comment.replies.length === 0) {
        return 0
      }
      let count = comment.replies.length
      comment.replies.forEach(reply => {
        count += this.getTotalRepliesCount(reply)
      })
      return count
    },
    sortCommentList (sortType) {
      if (sortType === 'recent') {
        this.sortIndex = 0
      } else {
        this.sortIndex = 1
      }
      this.order = sortType
      this.getCommentList()
    },
    handleUserProfile (userId) {
      if (userId) {
        const text = this.$router.resolve({name: 'userProfile', query: {id: userId}})
        window.open(text.href, '_blank')
      }
    },
    startReply (comment) {
      // 开始回复主评论
      this.replyingTo = comment.id
      this.replyParentId = null
      this.replyText = ''
      this.$nextTick(() => {
        const inputRef = this.$refs['replyInput' + comment.id]
        if (inputRef && inputRef[0]) {
          inputRef[0].focus()
        }
      })
    },
    startReplyToReply (parentComment, reply) {
      // 开始回复某个回复
      this.replyingTo = parentComment.id
      this.replyParentId = reply.id
      this.replyText = ''
      this.$nextTick(() => {
        const inputRef = this.$refs['replyInput' + parentComment.id]
        if (inputRef && inputRef[0]) {
          inputRef[0].focus()
        }
      })
    },
    sendReply (parentCommentId) {
      let text = this.replyText.trim()
      if (text.length <= 0) {
        return
      }
      let userId = this.$store.state.user.userId
      if (!userId) {
        this.$message.warn('请先登录！')
        this.$router.push({name: 'login'})
        return
      }
      
      // 保存当前展开状态，确保回复后保持展开
      const wasExpanded = this.expandedReplies.has(parentCommentId)
      
      let data = {
        content: text,
        book: this.bookId,
        user: userId,
        parent_comment: this.replyParentId || parentCommentId
      }
      
      createCommentApi(data).then(res => {
        this.replyText = ''
        this.replyingTo = null
        this.replyParentId = null
        
        // 如果之前是展开的，确保回复后也展开
        if (wasExpanded) {
          this.expandedReplies.add(parentCommentId)
        }
        
        this.getCommentList()
      }).catch(err => {
        console.log(err)
        this.$message.error('回复失败，请重试')
      })
    },
    cancelReply () {
      this.replyingTo = null
      this.replyParentId = null
      this.replyText = ''
    },
    isMyComment (comment) {
      // 检查是否是当前用户的评论
      return this.currentUserId && comment.user_id && String(comment.user_id) === String(this.currentUserId)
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
    toggleReplies (commentId) {
      // 切换回复列表的展开/折叠状态
      if (this.expandedReplies.has(commentId)) {
        this.expandedReplies.delete(commentId)
      } else {
        this.expandedReplies.add(commentId)
      }
      // 触发响应式更新
      this.$forceUpdate()
    }
  }
}
</script>
<style scoped lang="less">

.hide {
  display: none;
}

.detail-content {
  display: flex;
  flex-direction: column;
  width: 1100px;
  margin: 4px auto;
}

.flex-view {
  display: -webkit-box;
  display: -ms-flexbox;
  display: flex;
}

.hidden-lg {
  display: none !important;
}

.book-infos-view {
  display: flex;
  margin: 89px 0 40px;
  overflow: hidden;

  .book-infos {
    -webkit-box-flex: 1;
    -ms-flex: 1;
    flex: 1;
    display: flex;
  }

  .mobile-share-box {
    height: 38px;
    background: transparent;
    padding: 0 16px;
    margin: 12px 0;
    font-size: 0;
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;
    -webkit-box-pack: justify;
    -ms-flex-pack: justify;
    justify-content: space-between;

    .state {
      width: 64px;
      height: 24px;
      line-height: 24px;
      background: rgba(70, 132, 226, .1);
      border-radius: 2px;
      font-weight: 500;
      font-size: 12px;
      color: #4684e2;
      text-align: center;
    }

    .share-img {
      background: #fff;
      width: 38px;
      height: 38px;
      border-radius: 50%;
      text-align: center;

      img {
        position: relative;
        top: 4px;
        width: 24px;
      }
    }
  }

  .book-img-box {
    -webkit-box-flex: 0;
    -ms-flex: 0 0 235px;
    flex: 0 0 235px;
    margin: 0 40px 0 0;

    img {
      width: 235px;
      height: 339px;
      display: block;
      margin: 0 auto;
      border: 1px solid #eee;
      border-radius: 4px;
    }
  }

  .book-info-box {
    text-align: left;
    padding: 0;
    margin: 0;
  }

  .book-state {
    height: 26px;
    line-height: 26px;

    .state {
      font-weight: 500;
      color: #4684e2;
      background: rgba(70, 132, 226, .1);
      border-radius: 2px;
      padding: 5px 8px;
      margin-right: 16px;
    }

    span {
      font-size: 14px;
      color: #152844;
    }
  }

  .book-name {
    font-size: 24px;
    line-height: 32px;
    margin: 16px 0;
  }

  .translators, .authors {
    line-height: 18px;
    font-size: 14px;
    margin: 8px 0;
    -webkit-box-align: start;
    -ms-flex-align: start;
    align-items: flex-start;
    -webkit-box-pack: start;
    -ms-flex-pack: start;
    justify-content: flex-start;

    .name {
      color: #315c9e;
      white-space: normal;
    }
  }

  .tags-view {
    line-height: 18px;
    font-size: 14px;
    margin: 8px 0;
    -webkit-box-align: start;
    -ms-flex-align: start;
    align-items: flex-start;
    -webkit-box-pack: start;
    -ms-flex-pack: start;
    justify-content: flex-start;

    .tags-label {
      color: #152844;
      margin-right: 8px;
      white-space: nowrap;
    }

    .tags-list {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;

      .tag-item {
        display: inline-block;
        padding: 2px 8px;
        background: #e6f7ff;
        color: #4684e2;
        border-radius: 4px;
        font-size: 12px;
        line-height: 20px;
        border: 1px solid #91d5ff;
      }

      .tags-empty {
        color: #999;
        font-size: 12px;
        font-style: italic;
      }
    }
  }

  .tags {
    position: absolute;
    bottom: 20px;
    margin-top: 16px;

    .category-box {
      color: #152844;
      font-size: 14px;

      .title {
        color: #787878;
      }
    }
  }

  .book-counts {
    -webkit-box-flex: 0;
    -ms-flex: 0 0 235px;
    flex: 0 0 235px;
    margin-left: 20px;
  }

  .pointer {
    cursor: pointer;
  }

  .count-item {
    height: 64px;
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;
    cursor: pointer;
  }

  .count-img {
    -webkit-box-flex: 0;
    -ms-flex: 0 0 32px;
    flex: 0 0 32px;
    margin-right: 24px;
    font-size: 0;

    img {
      width: 100%;
      display: block;
    }
  }

  .count-box {
    position: relative;
    border-bottom: 1px solid #cedce4;
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;
    -webkit-box-pack: justify;
    -ms-flex-pack: justify;
    justify-content: space-between;
    -webkit-box-flex: 1;
    -ms-flex: 1;
    flex: 1;
    height: 100%;
  }

  .count-text-box {
    font-size: 0;

    .count-title {
      color: #152844;
      font-weight: 600;
      font-size: 16px;
      line-height: 18px;
      display: block;
      height: 18px;
    }
  }

  .count-num-box {
    font-weight: 600;
    font-size: 20px;
    line-height: 24px;
    color: #152844;
  }
}

.buy-way {
  overflow: hidden;

  .title {
    font-weight: 600;
    font-size: 18px;
    height: 26px;
    line-height: 26px;
    color: #152844;
    margin-bottom: 12px;
  }

  .buy-way-item {
    background: #fbfeff;
    border: 1px solid #cedce4;
    border-radius: 4px;
    -webkit-box-flex: 0;
    margin-right: 20px;
    -ms-flex: 0 0 255px;
    flex: 0 0 255px;
    padding: 10px;

    .name {
      font-weight: 500;
      font-size: 16px;
      line-height: 24px;
      color: #152844;
      height: 24px;
      margin-bottom: 12px;
    }

    .points-info {
      margin: 8px 0;
      font-size: 14px;
      
      .points-label {
        color: #8c8c8c;
      }
      
      .points-value {
        color: #4684e2;
        font-weight: 600;
        margin-left: 4px;
        
        &.free {
          color: #52c41a;
        }
        
        &.insufficient {
          color: #ff4d4f;
        }
      }
    }
    
    .user-points-info {
      margin: 4px 0 8px;
      font-size: 13px;
      
      .points-label {
        color: #8c8c8c;
      }
      
      .points-value {
        color: #152844;
        font-weight: 600;
        margin-left: 4px;
      }
    }

    .price {
      position: relative;
      line-height: 24px;
    }

    .price-text {
      color: #ff7b31;
      font-size: 18px;
      font-weight: 700;
    }

    .buy-btn {
      cursor: pointer;
      display: block;
      background: #4684e2;
      border-radius: 4px;
      text-align: center;
      color: #fff;
      font-size: 14px;
      height: 32px;
      line-height: 32px;
      width: 76px;
      outline: none;
      border: none;
      margin-top: 12px;
      
      &:disabled {
        background: #d9d9d9;
        cursor: not-allowed;
      }
    }

    .buy-btn img {
      width: 12px;
      margin-right: 2px;
      vertical-align: middle;
    }

    .buy-btn span {
      vertical-align: middle;
    }
  }
}

.book-content-view {
  margin-top: 40px;
  padding-bottom: 50px;
}

.main-content {
  -webkit-box-flex: 1;
  -ms-flex: 1;
  flex: 1;

  .text {
    color: #484848;
    font-size: 16px;
    line-height: 26px;
    padding-left: 12px;
    margin: 11px 0;
    white-space: pre-wrap;
  }
}

.main-tab {
  border-bottom: 1px solid #cedce4;
}

.order-view {
  position: relative;
  color: #6c6c6c;
  font-size: 14px;
  line-height: 40px;

  .title {
    margin-right: 8px;
  }

  .tab {
    margin-right: 20px;
    cursor: pointer;
    color: #5f77a6;
    font-size: 16px;
    cursor: pointer;
  }

  .tab-select {
    color: #152844;
    font-weight: 600;
  }

  .tab-underline {
    position: absolute;
    bottom: 0;
    left: 84px;
    width: 16px;
    height: 4px;
    background: #4684e2;
    -webkit-transition: left .3s;
    transition: left .3s;
  }
}

.recommend {
  -webkit-box-flex: 0;
  -ms-flex: 0 0 235px;
  flex: 0 0 235px;
  margin-left: 20px;

  .title {
    font-weight: 600;
    font-size: 18px;
    line-height: 26px;
    color: #152844;
    margin-bottom: 12px;
  }

  .books {
    border-top: 1px solid #cedce4;

    .book-item {
      position: relative;
      -webkit-box-flex: 1;
      -ms-flex: 1;
      flex: 1;
      min-width: 255px;
      max-width: 255px;
      margin: 16px 0;
      height: fit-content;
      border-radius: 4px;
      overflow: hidden;
      cursor: pointer;

      .img-view {
        background: #eaf1f5;
        font-size: 0;
        text-align: center;
        height: 156px;
        padding: 8px 0;

        img {
          height: 100%;
          display: block;
          margin: 0 auto;
          border-radius: 4px;
          -webkit-box-sizing: border-box;
          box-sizing: border-box;
        }
      }

      .info-view {
        background: #f6f9fb;
        text-align: center;
        height: 108px;
        overflow: hidden;
        padding: 0 16px;

        h3 {
          color: #1c355a;
          font-weight: 500;
          font-size: 16px;
          line-height: 20px;
          overflow: hidden;
          text-overflow: ellipsis;
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
          margin: 12px 0 8px;
        }

        .authors {
          color: #6f6f6f;
          font-size: 12px;
          line-height: 14px;
          margin-top: 4px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .translators {
          color: #6f6f6f;
          font-size: 12px;
          line-height: 14px;
          margin-top: 4px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }
    }
  }
}

.flex-view {
  display: flex;
}

.book-comment {
  .title {
    font-weight: 600;
    font-size: 14px;
    line-height: 22px;
    height: 22px;
    color: #152844;
    margin: 24px 0 12px;
  }

  .publish {
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;

    .mine-img {
      -webkit-box-flex: 0;
      -ms-flex: 0 0 40px;
      flex: 0 0 40px;
      margin-right: 12px;
      border-radius: 50%;
      width: 40px;
      height: 40px;
    }

    .content-input {
      -webkit-box-flex: 1;
      -ms-flex: 1;
      flex: 1;
      background: #f6f9fb;
      border-radius: 4px;
      height: 32px;
      line-height: 32px;
      color: #484848;
      padding: 5px 12px;
      white-space: nowrap;
      outline: none;
      border: 0px;
    }

    .send-btn {
      margin-left: 10px;
      background: #4684e2;
      border-radius: 4px;
      -webkit-box-flex: 0;
      -ms-flex: 0 0 80px;
      flex: 0 0 80px;
      color: #fff;
      font-size: 14px;
      text-align: center;
      height: 32px;
      line-height: 32px;
      outline: none;
      border: 0px;
      cursor: pointer;
    }
  }

  .tab-view {
    -webkit-box-pack: justify;
    -ms-flex-pack: justify;
    justify-content: space-between;
    font-size: 14px;
    -webkit-box-align: center;
    -ms-flex-align: center;
    align-items: center;
    margin: 24px 0;

    .count-text {
      color: #484848;
      float: left;
    }

    .tab-box {
      color: #5f77a6;
      -webkit-box-align: center;
      -ms-flex-align: center;
      align-items: center;

      .tab-select {
        color: #152844;
      }

      span {
        cursor: pointer;
      }
    }

    .line {
      width: 1px;
      height: 12px;
      margin: 0 12px;
      background: #cedce4;
    }
  }
}

.comments-list {
  .comment-item {
    .flex-item {
      -webkit-box-align: center;
      -ms-flex-align: center;
      align-items: center;
      padding-top: 16px;

      .avator {
        -webkit-box-flex: 0;
        -ms-flex: 0 0 40px;
        flex: 0 0 40px;
        width: 40px;
        height: 40px;
        margin-right: 12px;
        border-radius: 50%;
        cursor: pointer;
      }

      .person {
        -webkit-box-flex: 1;
        -ms-flex: 1;
        flex: 1;
      }

      .name {
        color: #152844;
        font-weight: 600;
        font-size: 14px;
        line-height: 22px;
        height: 22px;
        cursor: pointer;
      }

      .time {
        color: #5f77a6;
        font-size: 12px;
        line-height: 16px;
        height: 16px;
        margin-top: 2px;
      }

      .float-right {
        color: #4684e2;
        font-size: 14px;
        float: right;

        span {
          margin-left: 19px;
          cursor: pointer;
        }
        
        .like-btn {
          color: #4684e2;
          
          &.liked {
            color: #999;
          }
          
          &:hover {
            color: #2d5aa0;
            text-decoration: underline;
          }
          
          &.liked:hover {
            color: #999;
            text-decoration: none;
          }
        }

        .num {
          color: #152844;
          margin-left: 6px;
          cursor: auto;
        }
      }
    }
  }
}

.comment-content {
  margin-top: 8px;
  color: #484848;
  font-size: 14px;
  line-height: 22px;
  padding-bottom: 16px;
  margin-left: 52px;
  overflow: hidden;
  word-break: break-word;
  border-bottom: 1px dashed #cedce4;
  
  // 如果有回复列表，就不显示下边框（由回复列表的上边框处理）
  &.has-replies {
    border-bottom: none;
    padding-bottom: 0;
  }
}

.replies-list {
  margin-left: 52px;
  margin-top: 0;
  padding-top: 0;
  border-top: 1px dashed #cedce4;
  
  .replies-toggle {
    padding: 8px 0;
    margin-left: 0;
    
    .toggle-btn {
      color: #4684e2;
      font-size: 14px;
      cursor: pointer;
      
      &:hover {
        text-decoration: underline;
      }
    }
  }
  
  // 确保第一个回复项紧贴上边框
  .reply-item:first-child {
    margin-top: 0;
    padding-top: 12px;
  }
}

.reply-input-box {
  margin-left: 52px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #cedce4;
  
  .publish {
    margin-top: 0;
  }
  
  .cancel-btn {
    margin-left: 8px;
    padding: 0 12px;
    height: 32px;
    background: #f5f5f5;
    border: 1px solid #d9d9d9;
    border-radius: 4px;
    color: #152844;
    font-size: 14px;
    cursor: pointer;
    
    &:hover {
      background: #e6e6e6;
    }
  }
}

.infinite-loading-container {
  clear: both;
  text-align: center;
}
</style>
