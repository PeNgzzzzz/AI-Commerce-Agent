import React from 'react'
import { Box, Avatar, Stack, Typography } from '@mui/material'
import { useTheme } from '@mui/material/styles'
import RobotIcon from '@mui/icons-material/SmartToy'
import UserIcon from '@mui/icons-material/Person'
import ReactMarkdown from 'react-markdown'

/**
 * Single message bubble, renders user/assistant messages and images.
 */
export default function MessageBubble({ role, content, onImageLoad }) {
  const theme = useTheme()
  const isUser = role === 'user'

  const userBg = theme.palette.primary.main
  const userColor = theme.palette.primary.contrastText
  const assistantBg = theme.palette.background.paper
  const assistantColor = theme.palette.text.primary

  return (
    <Stack
      direction="row"
      spacing={1}
      justifyContent={isUser ? 'flex-end' : 'flex-start'}
      mb={1}
      px={1}
    >
      {!isUser && (
        <Avatar sx={{ bgcolor: theme.palette.grey[500] }}>
          <RobotIcon />
        </Avatar>
      )}

      <Box
        sx={{
          maxWidth: '70%',
          px: 2,
          py: 1,
          borderRadius: 2,
          bgcolor: isUser ? userBg : assistantBg,
          color: isUser ? userColor : assistantColor,
          fontSize: 18,
          wordBreak: 'break-word',
          whiteSpace: 'pre-wrap',
          overflowWrap: 'break-word',
        }}
      >
        {typeof content === 'object' && content?.image ? (
          <Box>
            {content.text ? (
              <Typography variant="body2" sx={{ mb: 1 }}>
                {content.text}
              </Typography>
            ) : null}
            <img
              src={content.image}
              alt={isUser ? 'uploaded by user' : 'uploaded by assistant'}
              style={{
                display: 'block',
                maxWidth: 'min(220px, 100%)',
                maxHeight: 220,
                borderRadius: 8,
                objectFit: 'cover',
              }}
              onLoad={onImageLoad}
            />
          </Box>
        ) : isUser ? (
          <Typography variant="body2">{content}</Typography>
        ) : (
          <ReactMarkdown
            disallowedElements={['img']}
            components={{
              h1: ({children}) => <Typography variant="h6" sx={{ fontWeight: 700, mt: 1 }} children={children} />,
              h2: ({children}) => <Typography variant="subtitle1" sx={{ fontWeight: 600, mt: 1 }} children={children} />,
              h3: ({children}) => <Typography variant="subtitle2" sx={{ fontWeight: 600, mt: 1 }} children={children} />,
              li: ({children}) => <li style={{ marginLeft: 12, marginBottom: 2 }} children={children} />,
              strong: ({children}) => <strong style={{ fontWeight: 700 }} children={children} />,
              p: ({children}) => <Typography variant="body2" paragraph sx={{ mb: 1 }} children={children} />,
            }}
          >
            {content}
          </ReactMarkdown>
        )}
      </Box>

      {isUser && (
        <Avatar sx={{ bgcolor: theme.palette.primary.light }}>
          <UserIcon />
        </Avatar>
      )}
    </Stack>
  )
}
