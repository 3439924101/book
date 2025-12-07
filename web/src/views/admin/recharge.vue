<template>
  <div class="page-view">
    <div class="table-operation">
      <a-space>
        <a-input-search 
          addon-before="用户名" 
          placeholder="请输入用户名搜索"
          enter-button 
          @search="onSearch" 
          @change="onSearchChange"
          style="width: 300px;"
        />
        <a-input-search 
          addon-before="订单号" 
          placeholder="请输入订单号搜索"
          enter-button 
          @search="onSearchOrder" 
          @change="onSearchOrderChange"
          style="width: 300px;"
        />
      </a-space>
    </div>
    <div class="table-wrap" ref="tableWrap">
      <a-table
        size="middle"
        rowKey="id"
        :loading="loading"
        :columns="columns"
        :data-source="data"
        :scroll="{ x: 'max-content' }"
        :pagination="{
          size: 'default',
          current: page,
          pageSize: pageSize,
          onChange: (current) => page = current,
          pageSizeOptions: ['10', '20', '30', '40'],
          showSizeChanger: true,
          showTotal: (total) => `共${total}条数据`
        }"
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
        <span slot="is_simulated" slot-scope="text">
          <a-tag :color="text ? 'orange' : 'green'">
            {{text ? '是' : '否'}}
          </a-tag>
        </span>
      </a-table>
    </div>
  </div>
</template>

<script>
import {listApi} from '@/api/admin/recharge'

const columns = [
  {
    title: '序号',
    dataIndex: 'index',
    key: 'index',
    align: 'center',
    width: 80
  },
  {
    title: '订单号',
    dataIndex: 'order_no',
    key: 'order_no',
    align: 'center',
    width: 200
  },
  {
    title: '用户名',
    dataIndex: 'username',
    key: 'username',
    align: 'center',
    width: 120
  },
  {
    title: '充值金额',
    dataIndex: 'amount',
    key: 'amount',
    align: 'center',
    width: 120,
    customRender: (text) => {
      return `${text}元`
    }
  },
  {
    title: '获得积分',
    dataIndex: 'points',
    key: 'points',
    align: 'center',
    width: 120
  },
  {
    title: '支付方式',
    dataIndex: 'payment_type',
    key: 'payment_type',
    align: 'center',
    width: 120,
    scopedSlots: { customRender: 'payment_type' }
  },
  {
    title: '是否模拟',
    dataIndex: 'is_simulated',
    key: 'is_simulated',
    align: 'center',
    width: 100,
    scopedSlots: { customRender: 'is_simulated' }
  },
  {
    title: '订单状态',
    dataIndex: 'status',
    key: 'status',
    align: 'center',
    width: 100,
    scopedSlots: { customRender: 'status' }
  },
  {
    title: '创建时间',
    dataIndex: 'create_time',
    key: 'create_time',
    align: 'center',
    width: 180
  },
  {
    title: '支付时间',
    dataIndex: 'pay_time',
    key: 'pay_time',
    align: 'center',
    width: 180
  }
]

export default {
  name: 'Recharge',
  data () {
    return {
      columns,
      data: [],
      loading: false,
      page: 1,
      pageSize: 10,
      username: '',
      orderNo: ''
    }
  },
  mounted () {
    this.getList()
  },
  methods: {
    getList () {
      this.loading = true
      const params = {}
      if (this.username) {
        params.username = this.username
      }
      if (this.orderNo) {
        params.keyword = this.orderNo
      }
      listApi(params).then(res => {
        this.data = res.data.map((item, index) => {
          return {
            ...item,
            index: index + 1
          }
        })
        this.loading = false
      }).catch(err => {
        this.$message.error(err.msg || '获取数据失败')
        this.loading = false
      })
    },
    onSearch (value) {
      this.username = value
      this.page = 1
      this.getList()
    },
    onSearchChange (e) {
      if (!e.target.value) {
        this.username = ''
        this.getList()
      }
    },
    onSearchOrder (value) {
      this.orderNo = value
      this.page = 1
      this.getList()
    },
    onSearchOrderChange (e) {
      if (!e.target.value) {
        this.orderNo = ''
        this.getList()
      }
    },
    getStatusText (status) {
      const statusMap = {
        'pending': '待支付',
        'paid': '已支付',
        'failed': '支付失败',
        'cancelled': '已取消'
      }
      return statusMap[status] || status
    },
    getStatusColor (status) {
      const colorMap = {
        'pending': 'orange',
        'paid': 'green',
        'failed': 'red',
        'cancelled': 'default'
      }
      return colorMap[status] || 'default'
    }
  }
}
</script>

<style scoped lang="less">
.page-view {
  padding: 24px;
  background: #fff;
  min-height: calc(100vh - 64px);

  .table-operation {
    margin-bottom: 16px;
  }

  .table-wrap {
    background: #fff;
  }
}
</style>














