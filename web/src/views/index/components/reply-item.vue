<template>
  <div class="reply-item" :class="{'has-nested': reply.replies && reply.replies.length > 0}">
    <img :src="getAvatarUrl(reply.user_avatar)" class="avator reply-avator" @click="handleUserProfile(reply.user)">
    <div class="reply-content-box">
      <div class="flex-item flex-view">
        <div class="person">
          <div class="name" @click="handleUserProfile(reply.user)">
            {{ reply.username }}
            <span v-if="reply.parent_username" class="reply-to">回复 @{{ reply.parent_username }}</span>
          </div>
          <div class="time">{{ reply.comment_time }}</div>
        </div>
        <div class="float-right">
          <span v-if="isMyReply" @click="handleDelete" class="delete-btn">删除</span>
          <span @click="handleReply">回复</span>
          <span 
            @click="handleLike" 
            :class="{'liked': reply.is_liked}"
            class="like-btn"
          >
            {{ reply.is_liked ? '取消推荐' : '推荐' }}
          </span>
          <span class="num">{{ reply.like_count }}</span>
        </div>
      </div>
      <p class="comment-content reply-content">{{ reply.content }}</p>
      
      <!-- 递归显示嵌套回复 -->
      <div class="nested-replies" v-if="reply.replies && reply.replies.length > 0">
        <reply-item
          v-for="nestedReply in reply.replies"
          :key="nestedReply.id"
          :reply="nestedReply"
          :parent-comment="parentComment"
          :get-avatar-url="getAvatarUrl"
          :handle-user-profile="handleUserProfile"
          :on-reply="onReply"
          :on-like="onLike"
          :current-user-id="currentUserId"
          :on-delete="onDelete"
          :show-toggle="false"
        />
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ReplyItem',
  props: {
    reply: {
      type: Object,
      required: true
    },
    parentComment: {
      type: Object,
      required: true
    },
    getAvatarUrl: {
      type: Function,
      required: true
    },
    handleUserProfile: {
      type: Function,
      required: true
    },
    onReply: {
      type: Function,
      required: true
    },
    onLike: {
      type: Function,
      required: true
    },
    currentUserId: {
      type: [Number, String],
      default: null
    },
    onDelete: {
      type: Function,
      default: null
    },
    showToggle: {
      type: Boolean,
      default: true
    }
  },
  computed: {
    isMyReply () {
      // 检查是否是当前用户的回复
      return this.currentUserId && this.reply.user_id && String(this.reply.user_id) === String(this.currentUserId)
    }
  },
  methods: {
    handleReply () {
      this.onReply(this.parentComment, this.reply)
    },
    handleLike () {
      this.onLike(this.reply.id)
    },
    handleDelete () {
      if (this.onDelete) {
        this.onDelete(this.reply.id)
      }
    }
  }
}
</script>

<style scoped lang="less">
.reply-item {
  display: flex;
  margin-top: 12px;
  margin-left: 0;
  padding-bottom: 12px;
  border-bottom: 1px dashed #cedce4;
  
  // 第一个回复项的上边距由父容器处理
  &:first-child {
    margin-top: 0;
    padding-top: 0;
  }
  
  // 如果有嵌套回复，不显示下边框（由嵌套回复容器的上边框处理）
  &.has-nested {
    border-bottom: none;
    padding-bottom: 0;
  }
  
  .reply-avator {
    width: 32px;
    height: 32px;
    margin-right: 8px;
    flex-shrink: 0;
    border-radius: 50%;
    cursor: pointer;
  }
  
  .reply-content-box {
    flex: 1;
    min-width: 0;
  }
  
  .reply-content {
    margin-left: 0;
    margin-top: 4px;
    padding-bottom: 0;
  }
  
  .reply-to {
    color: #4684e2;
    font-weight: normal;
    margin-left: 4px;
  }
}

.nested-replies {
  margin-left: -40px;
  margin-top: 0;
  padding-top: 12px;
  padding-left: 0;
  border-top: 1px dashed #cedce4;
  border-left: none;
  
  // 确保嵌套回复的第一项没有上边距（由容器的padding-top处理）
  .reply-item:first-child {
    margin-top: 0;
    padding-top: 0;
  }
}

.flex-item {
  display: flex;
  -webkit-box-align: center;
  -ms-flex-align: center;
  align-items: center;
  padding-top: 0;
  margin-bottom: 4px;

  .person {
    -webkit-box-flex: 1;
    -ms-flex: 1;
    flex: 1;
    min-width: 0;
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
    flex-shrink: 0;
    white-space: nowrap;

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
    
    .delete-btn {
      color: #ff4d4f;
      
      &:hover {
        color: #ff7875;
      }
    }

    .num {
      color: #152844;
      margin-left: 6px;
      cursor: auto;
    }
  }
}

.comment-content {
  margin-top: 0;
  color: #484848;
  font-size: 14px;
  line-height: 22px;
  overflow: hidden;
  word-break: break-word;
  padding-bottom: 0;
}
</style>
