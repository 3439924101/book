<template>
  <div class="content-list">
    <div class="list-title">充值记录</div>
    <div class="record-view">
      <a-table
        :columns="columns"
        :data-source="data"
        :loading="loading"
        :pagination="{
          current: page,
          pageSize: pageSize,
          total: total,
          showSizeChanger: true,
          showTotal: (total) => `共${total}条记录`,
          onChange: (current) => page = current,
          onShowSizeChange: (current, size) => { page = 1; pageSize = size }
        }"
        row-key="id"
      >
        <span slot="status" slot-scope="text">
          <a-tag :color="getStatusColor(text)">
            {{getStatusText(text)}}
          </a-tag>
        </span>
        <span slot="payment_type" slot-scope="text">
          <a-tag :color="text === 'simulated' ? 'orange' : 'blue'">
            {{text === 'simulated' ? '模拟充值' : text === 'wechat' ? '微信支付' : text === 'alipay' ? '支付宝' : text}}
          </a-tag>
        </span>
        <span slot="amount" slot-scope="text">
          <span style="color: #f5222d; font-weight: 600;">¥{{text}}</span>
        </span>
        <span slot="points" slot-scope="text">
          <span style="color: #4684e2; font-weight: 600;">+{{text}} 积分</span>
        </span>
        <span slot="action" slot-scope="text, record">
          <a-button type="link" size="small" @click="viewDetail(record)">查看详情</a-button>
          <a-button 
            v-if="record.status === 'pending'" 
            type="link" 
            size="small" 
            @click="cancelOrder(record)"
            style="color: #ff4d4f;"
          >
            取消订单
          </a-button>
        </span>
      </a-table>
    </div>

    <!-- 订单详情弹窗 -->
    <a-modal
      title="订单详情"
      :visible="detailVisible"
      @cancel="detailVisible = false"
      :footer="null"
      width="600px"
    >
      <div v-if="currentOrder" class="order-detail">
        <div class="detail-item">
          <span class="label">订单号：</span>
          <span class="value">{{currentOrder.order_no}}</span>
        </div>
        <div class="detail-item">
          <span class="label">充值金额：</span>
          <span class="value" style="color: #f5222d; font-weight: 600;">¥{{currentOrder.amount}}</span>
        </div>
        <div class="detail-item">
          <span class="label">获得积分：</span>
          <span class="value" style="color: #4684e2; font-weight: 600;">{{currentOrder.points}} 积分</span>
        </div>
        <div class="detail-item">
          <span class="label">订单状态：</span>
          <a-tag :color="getStatusColor(currentOrder.status)">
            {{getStatusText(currentOrder.status)}}
          </a-tag>
        </div>
        <div class="detail-item">
          <span class="label">支付方式：</span>
          <a-tag :color="currentOrder.payment_type === 'simulated' ? 'orange' : 'blue'">
            {{currentOrder.payment_type === 'simulated' ? '模拟充值' : currentOrder.payment_type === 'wechat' ? '微信支付' : currentOrder.payment_type === 'alipay' ? '支付宝' : currentOrder.payment_type}}
          </a-tag>
        </div>
        <div class="detail-item">
          <span class="label">创建时间：</span>
          <span class="value">{{currentOrder.create_time}}</span>
        </div>
        <div class="detail-item" v-if="currentOrder.pay_time">
          <span class="label">支付时间：</span>
          <span class="value">{{currentOrder.pay_time}}</span>
        </div>
      </div>
    </a-modal>
  </div>
</template>

<script>
import {rechargeListApi, rechargeDetailApi, rechargeCancelApi} from '@/api/index/user'

const columns = [
  {
    title: '订单号',
    dataIndex: 'order_no',
    key: 'order_no',
    width: 200,
    ellipsis: true
  },
  {
    title: '充值金额',
    dataIndex: 'amount',
    key: 'amount',
    width: 120,
    align: 'center',
    scopedSlots: { customRender: 'amount' }
  },
  {
    title: '获得积分',
    dataIndex: 'points',
    key: 'points',
    width: 120,
    align: 'center',
    scopedSlots: { customRender: 'points' }
  },
  {
    title: '订单状态',
    dataIndex: 'status',
    key: 'status',
    width: 100,
    align: 'center',
    scopedSlots: { customRender: 'status' }
  },
  {
    title: '支付方式',
    dataIndex: 'payment_type',
    key: 'payment_type',
    width: 120,
    align: 'center',
    scopedSlots: { customRender: 'payment_type' }
  },
  {
    title: '创建时间',
    dataIndex: 'create_time',
    key: 'create_time',
    width: 180
  },
  {
    title: '操作',
    key: 'action',
    width: 150,
    align: 'center',
    scopedSlots: { customRender: 'action' }
  }
]

export default {
  name: 'RechargeRecordView',
  data () {
    return {
      columns,
      data: [],
      loading: false,
      page: 1,
      pageSize: 10,
      total: 0,
      detailVisible: false,
      currentOrder: null
    }
  },
  mounted () {
    this.getList()
  },
  methods: {
    getList () {
      this.loading = true
      rechargeListApi().then(res => {
        this.data = res.data || []
        this.total = this.data.length
        this.loading = false
      }).catch(err => {
        this.$message.error(err.msg || '获取充值记录失败')
        this.loading = false
      })
    },
    getStatusColor (status) {
      const colorMap = {
        'pending': 'orange',
        'paid': 'green',
        'failed': 'red',
        'cancelled': 'default'
      }
      return colorMap[status] || 'default'
    },
    getStatusText (status) {
      const textMap = {
        'pending': '待支付',
        'paid': '已支付',
        'failed': '支付失败',
        'cancelled': '已取消'
      }
      return textMap[status] || status
    },
    viewDetail (record) {
      this.loading = true
      rechargeDetailApi({order_id: record.id}).then(res => {
        this.currentOrder = res.data
        this.detailVisible = true
        this.loading = false
      }).catch(err => {
        this.$message.error(err.msg || '获取订单详情失败')
        this.loading = false
      })
    },
    cancelOrder (record) {
      const that = this
      this.$confirm({
        title: '确认取消',
        content: `确定要取消订单 ${record.order_no} 吗？`,
        onOk () {
          that.loading = true
          rechargeCancelApi({order_id: record.id}).then(res => {
            that.$message.success('订单已取消')
            that.getList()
            that.loading = false
          }).catch(err => {
            that.$message.error(err.msg || '取消订单失败')
            that.loading = false
          })
        }
      })
    }
  }
}
</script>

<style scoped lang="less">
.content-list {
  flex: 1;

  .list-title {
    color: #152844;
    font-weight: 600;
    font-size: 18px;
    height: 48px;
    margin-bottom: 4px;
    border-bottom: 1px solid #cedce4;
  }
}

.record-view {
  margin-top: 16px;
}

.order-detail {
  .detail-item {
    margin-bottom: 16px;
    font-size: 14px;

    .label {
      display: inline-block;
      width: 100px;
      color: #8c8c8c;
      text-align: right;
      margin-right: 12px;
    }

    .value {
      color: #152844;
    }
  }
}
</style>













