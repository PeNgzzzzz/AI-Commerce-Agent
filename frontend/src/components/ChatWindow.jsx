import { useEffect, useRef } from 'react'
import { Box, Button, Chip, Stack, Typography } from '@mui/material'
import productImage from '../productImage'
import MessageBubble from './MessageBubble'
import BundlePanel from './BundlePanel'
import ProductCard from './ProductCard'
import TypingIndicator from './TypingIndicator'

const labels = {
  search_products: 'Catalog search', refine_search: 'Updated filters', find_cheaper: 'Lower price',
  find_similar: 'Visual alternatives', get_product_details: 'Product details', compare_products: 'Comparison',
  show_more: 'Next page', search_image: 'Photo search', search_multimodal: 'Photo and text',
  choose_product: 'Selected option',
  try_alternative: 'Tried your second choice',
  plan_bundle: 'Shopping list', search_candidates: 'Item searches', optimize_bundle: 'Bundle optimization',
  replan_bundle: 'Revised budget or filters', replace_item: 'Replacement', lock_item: 'Item lock',
  unlock_item: 'Unlock', add_item: 'Added item', remove_item: 'Removed item',
  choose_cheapest: 'Lowest price', explain_tradeoff: 'Price check', restore_bundle: 'Previous bundle',
  confirm_category: 'Product type confirmed', correct_attribute: 'Correction applied',
  reject_results: 'Items hidden', refine_visual_reference: 'New style reference',
  skip_clarification: 'Original matches',
  restore_context: 'Conversation refreshed',
  show_preferences: 'Your preferences', save_preference: 'Preference saved', forget_preferences: 'Preferences cleared',
  pause_memory: 'Memory paused', resume_memory: 'Memory on', memory_status: 'Preference settings',
  ask_preference: 'Style preference', skip_preference: 'Choice skipped', select_product: 'Your selection',
  gift_mode: 'Shopping for a gift', personal_mode: 'Shopping for yourself', explain_preference: 'Why this item',
  general_chat: 'Conversation',
  ask_clarification: 'More information needed', start_over: 'New search', decline: 'Filters kept',
  read_only: 'Catalog only', help: 'Shopping help',
}

function activeFilters(agent) {
  const f = agent.filters
  const labels = []
  if (agent.visual) labels.push(agent.reference_id ? 'Selected product photo' : 'Uploaded photo')
  if (agent.inferred_article) labels.push('Interpreted as ' + agent.inferred_article.replaceAll('_', ' '))
  if (f.subcategories) labels.push(f.subcategories.join(' / ').replaceAll('_', ' '))
  if (f.excluded_subcategories) labels.push('Exclude ' + f.excluded_subcategories.join(', ').replaceAll('_', ' '))
  if (f.colors) labels.push(f.colors.join(' / '))
  if (f.brands) labels.push(f.brands.join(' / '))
  if (f.min_price != null) labels.push((f.min_inclusive ? '≥ $' : '> $') + f.min_price)
  if (f.max_price != null) labels.push((f.max_inclusive ? '≤ $' : '< $') + f.max_price)
  if (f.in_stock) labels.push('In stock')
  if (f.excluded_colors) labels.push('Exclude ' + f.excluded_colors.join(', '))
  if (f.excluded_brands) labels.push('Exclude ' + f.excluded_brands.join(', '))
  return labels
}

const savedOrder = {
  previous: 'most recent', second: 'second most recent', third: 'third most recent',
  fourth: 'fourth most recent', oldest: 'oldest saved',
}

function actionLabel(step, plan) {
  if (step.name === 'search_products') {
    if (plan?.source === 'saved') return 'Used saved filters'
    if (plan?.treatment === 'recall' && savedOrder[plan.saved_rank]) {
      return 'Reopened search · ' + savedOrder[plan.saved_rank]
    }
    if (plan?.treatment === 'recall') return 'Reopened search'
  }
  return step.field === 'category' ? 'Confirm product type' : labels[step.name] ?? step.name
}

function ToolSummary({ agent }) {
  const filters = activeFilters(agent)
  const plan = agent.plan
  const model = { qwen: 'Qwen', openai: 'OpenAI' }[agent.planner]
  const choice = agent.steps.find(step => step.name === 'choose_product')
  const criterion = { price: 'Lowest price', rating: 'Highest rating' }[choice?.priority]
  return (
    <Stack spacing={0.75} mb={1}>
      <Stack direction="row" gap={1} flexWrap="wrap" alignItems="center" aria-label="Agent actions">
        {plan && model && (
          <Typography variant="caption" fontWeight={600} color="text.secondary"
            title={[
              plan.route, plan.goal, plan.scope, plan.treatment,
              plan.target && ('target ' + plan.target),
              plan.source === 'saved' && 'source saved search',
              plan.source === 'unknown' && 'filter source unclear',
              plan.saved_rank && ('saved search ' + plan.saved_rank),
              plan.review,
            ].filter(Boolean).join(' · ')}>
            {model}
          </Typography>
        )}
        {agent.steps.map((step, index) => (
          <Typography key={index + step.name} variant="caption" color="text.secondary" title={step.name}>
            {index > 0 && '→ '}{actionLabel(step, plan)}
            {step === choice && criterion
              ? ` · ${criterion} among ${choice.positions.map(n => '#' + n).join(', ')}`
              : step.count != null && ` · ${step.count}`}
          </Typography>
        ))}
        {agent.fallback && <Typography variant="caption" color="warning.main">
          {{ retrieval: 'Lexical fallback', visual: 'Photo fallback', planner: 'Local fallback',
            policy: 'Plan unavailable · please retry' }[agent.fallback]}
        </Typography>}
      </Stack>
      {filters.length > 0 && (
        <Stack direction="row" gap={0.75} flexWrap="wrap" aria-label="Search filters">
          {filters.map(label => <Chip size="small" key={label} label={label} />)}
        </Stack>
      )}
    </Stack>
  )
}

function Comparison({ rows }) {
  const lowest = Math.min(...rows.map(({ product }) => product.price))
  const fields = [
    ['Price', p => '$' + p.price.toFixed(2)],
    ['Rating', p => p.rating == null ? '—' : p.rating.toFixed(1) + ' / 5'],
    ['Color', p => p.color],
    ['Stock', p => p.inventory_status?.replaceAll('_', ' ')],
    ['Material', p => p.material],
    ['Use cases', p => p.use_cases?.slice(0, 2).join(', ')],
  ]
  return (
    <Box sx={{ borderRadius: 3, overflow: 'hidden', border: 1, borderColor: 'divider', bgcolor: 'background.paper' }}>
      <Box component="table" aria-label="Product comparison" sx={{
        width: '100%', tableLayout: 'fixed', textAlign: 'left', borderCollapse: 'collapse',
        fontSize: { xs: 12, sm: 14 }, '& td, & th': { p: { xs: 0.9, sm: 1.5 }, overflowWrap: 'anywhere', verticalAlign: 'top' },
        '& tbody tr': { borderTop: 1, borderColor: 'divider' }, '& tbody th': { color: 'text.secondary', fontWeight: 500 },
      }}>
        <thead>
          <tr>
            <Box component="th" scope="col" sx={{ width: { xs: 66, sm: 110 } }}>Option</Box>
            {rows.map(({ position, product }) => (
              <th scope="col" key={product.id}>
                <Box component="img" alt="" src={productImage(product.image_path)}
                  sx={{ width: '100%', height: { xs: 68, sm: 104 }, objectFit: 'contain', bgcolor: '#fff', borderRadius: 1.5 }} />
                <Box color="primary.main" mb={0.5}>#{position}</Box>
                {product.name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {fields.map(([label, format]) => (
            <tr key={label}>
              <th scope="row">{label}</th>
              {rows.map(({ product }) => (
                <Box component="td" key={product.id}
                  color={label === 'Price' && product.price === lowest ? 'primary.main' : 'text.primary'}
                  fontWeight={label === 'Price' ? 700 : 400}>
                  {format(product) ?? '—'}
                </Box>
              ))}
            </tr>
          ))}
        </tbody>
      </Box>
    </Box>
  )
}

function StyleChoice({ options, suggestions, loading, latest, onFollowUp }) {
  return (
    <Box role="group" aria-label="Style choices" sx={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: 1.25 }}>
      {options.map(({ product, position }, i) => (
        <Stack key={product.id} spacing={1} borderRadius={3} p={1.25} bgcolor="background.paper">
          <Box component="img" src={productImage(product.image_path)} alt={product.name}
            sx={{ width: '100%', height: { xs: 125, sm: 200 }, objectFit: 'contain', bgcolor: '#fff', borderRadius: 2 }} />
          <Typography variant="body2" flexGrow={1} sx={{ overflowWrap: 'anywhere' }}>
            <b>#{position}</b> {product.name}
          </Typography>
          <Typography variant="caption" color="text.secondary">{product.color} · {'$' + product.price.toFixed(2)}</Typography>
          {latest && <Button variant="contained" disableElevation disabled={loading}
            onClick={() => onFollowUp(suggestions[i])}>{suggestions[i]}</Button>}
        </Stack>
      ))}
    </Box>
  )
}

function Reply({ message, latest, loading, onSearchSimilar, onFollowUp }) {
  const { agent, products, type, content } = message
  const options = products.map((product, i) => ({
    product, position: agent ? agent.visible_ids.indexOf(String(product.id)) + 1 : i + 1,
  }))
  const decision = type === 'decision' && agent?.steps.find(step => step.name === 'choose_product')
  const compared = agent?.steps?.find(step => step.name === 'compare_products')?.positions || []
  const rows = compared.map(n => options.find(o => o.position === n)).filter(Boolean)
  const cards = options.filter(o => !compared.includes(o.position) || (decision && agent.selected.includes(o.position)))
  const choosingType = agent?.pending === 'category'
  const choosingStyle = agent?.pending === 'preference'
  const choices = choosingStyle ? agent.suggestions.slice(2) : agent?.suggestions
  const personalized = ['device', 'session'].includes(agent?.memory)
  return (
    <Box component="section" aria-label={agent ? 'Shopping turn ' + agent.turn : 'Reply'}>
      <MessageBubble role="assistant" content={content} />
      {agent && <ToolSummary agent={agent} />}
      {rows.length >= 2 && <Comparison rows={rows} />}
      {choosingStyle && <StyleChoice options={options} suggestions={agent.suggestions}
        latest={latest} loading={loading} onFollowUp={onFollowUp} />}
      {agent?.bundle && <BundlePanel agent={agent} products={products} loading={loading}
        latest={latest} onFollowUp={onFollowUp} />}
      {!choosingStyle && !agent?.bundle && cards.length > 0 && (
        <Box sx={{ display: 'grid', gap: 1.5, mt: 1.5, gridTemplateColumns: {
          xs: 'minmax(0, 1fr)', sm: 'repeat(auto-fit, minmax(min(215px, 100%), 1fr))',
        } }}>
          {cards.map(({ position, product }) => (
            <ProductCard key={product.id} product={product} position={position}
              selectedFor={decision && agent.selected.includes(position) ? decision.priority : undefined}
              personalized={personalized}
              onFeedback={latest && agent && !agent.pending && position > 0 ? onFollowUp : undefined}
              disabled={loading} onSearchSimilar={onSearchSimilar} />
          ))}
        </Box>
      )}
      {latest && agent && !agent.bundle && (
        <Stack direction="row" gap={1} flexWrap="wrap" mt={1.5} role="group"
          aria-label={choosingType ? 'Choose a product type' : 'Suggested follow-ups'}>
          {agent.can_compare_styles && <Button onClick={() => onFollowUp('Compare styles')}
            variant="outlined" disabled={loading} size="small" sx={{ borderRadius: 5, px: 1.5 }}>
            Compare styles
          </Button>}
          {choices.map((text, i) => {
            const choice = choosingType && i < agent.category_options.length
            return (
              <Button key={text} onClick={() => onFollowUp(choice ? `#${i + 1} ${text}` : text)}
                variant={choice ? 'contained' : 'outlined'} disabled={loading} disableElevation
                size={choosingType ? 'medium' : 'small'} sx={{ borderRadius: 5, px: 1.5 }}>
                {choice && <Box component="span" mr={0.75} sx={{ opacity: 0.7 }}>#{i + 1}</Box>}
                {text}
              </Button>
            )
          })}
        </Stack>
      )}
    </Box>
  )
}

export default function ChatWindow({ messages, loading, onSearchSimilar, onFollowUp }) {
  const conversation = useRef(null)
  const revealLatest = () => {
    // Long responses should start at the first option, including after a lazy mount.
    conversation.current?.lastElementChild?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
  useEffect(revealLatest, [messages, loading])
  return (
    <Stack ref={conversation} spacing={2} maxWidth={800} mx="auto" sx={{ '& > *': { scrollMarginTop: 12 } }}>
      {messages.map((message, i) => message.role === 'user'
        ? <MessageBubble key={i} role="user" content={message.content} onImageLoad={revealLatest} />
        : <Reply key={i} message={message} latest={i === messages.length - 1} loading={loading}
          onFollowUp={onFollowUp} onSearchSimilar={onSearchSimilar} />
      )}
      {loading && <TypingIndicator />}
    </Stack>
  )
}
