import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import './App.css'

// 背景组件
function BackgroundEffects() {
  return (
    <div className="background-effects">
      <div className="floating-shape"></div>
      <div className="floating-shape"></div>
      <div className="floating-shape"></div>
    </div>
  )
}

// 玩家状态栏
function PlayerStatus({ player }) {
  return (
    <motion.div 
      className="player-status"
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="status-item hp">
        <span className="status-icon">❤️</span>
        <span className="status-value">{player.hp}/{player.max_hp}</span>
        <div className="status-bar">
          <div className="status-bar-fill" style={{ width: `${(player.hp / player.max_hp) * 100}%` }}></div>
        </div>
      </div>
      
      <div className="status-item money">
        <span className="status-icon">💰</span>
        <span className="status-value">{player.money}</span>
      </div>
      
      <div className="status-item charm">
        <span className="status-icon">✨</span>
        <span className="status-value">{player.charm}</span>
        <div className="status-bar">
          <div className="status-bar-fill charm-bar" style={{ width: `${player.charm}%` }}></div>
        </div>
      </div>
      
      <div className="status-item embarrassment">
        <span className="status-icon">😰</span>
        <span className="status-value">{player.embarrassment}</span>
        <div className="status-bar">
          <div className="status-bar-fill embarrassment-bar" style={{ width: `${player.embarrassment}%` }}></div>
        </div>
      </div>
      
      <div className="status-item energy">
        <span className="status-icon">⚡</span>
        <span className="status-value">{player.energy}/{player.max_energy}</span>
        <div className="status-bar">
          <div className="status-bar-fill energy-bar" style={{ width: `${(player.energy / player.max_energy) * 100}%` }}></div>
        </div>
      </div>
      
      <div className="status-item day">
        <span className="status-icon">📅</span>
        <span className="status-value">第{player.day}天</span>
      </div>
    </motion.div>
  )
}

// 任务面板
function QuestPanel({ quests, activeQuests }) {
  const [expanded, setExpanded] = useState(false)
  
  return (
    <motion.div 
      className="quest-panel"
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
    >
      <div className="quest-header" onClick={() => setExpanded(!expanded)}>
        <span>📋 任务</span>
        <span className="quest-toggle">{expanded ? '▼' : '◀'}</span>
      </div>
      
      <AnimatePresence>
        {expanded && (
          <motion.div 
            className="quest-list"
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
          >
            {activeQuests.length > 0 ? (
              activeQuests.map((quest, index) => (
                <div key={index} className={`quest-item ${quest.quest_type.toLowerCase()}`}>
                  <div className="quest-name">
                    <span className="quest-type-badge">{quest.quest_type}</span>
                    {quest.name}
                  </div>
                  <div className="quest-desc">{quest.description}</div>
                </div>
              ))
            ) : (
              <div className="quest-empty">暂无进行中的任务</div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

// 事件提示
function EventToast({ event, onClose }) {
  useEffect(() => {
    if (event) {
      const timer = setTimeout(onClose, 3000)
      return () => clearTimeout(timer)
    }
  }, [event, onClose])
  
  if (!event) return null
  
  return (
    <motion.div 
      className="event-toast"
      initial={{ opacity: 0, y: 50 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 50 }}
    >
      {event.type === 'status_change' && (
        <div className="event-content">
          {Object.entries(event.changes).map(([key, value]) => (
            <span key={key} className={`event-change ${value > 0 ? 'positive' : 'negative'}`}>
              {key === 'money' && `💰${value > 0 ? '+' : ''}${value}`}
              {key === 'charm' && `✨${value > 0 ? '+' : ''}${value}`}
              {key === 'embarrassment' && `😰+${value}`}
              {key === 'hp' && `❤️${value > 0 ? '+' : ''}${value}`}
              {key === 'energy' && `⚡${value > 0 ? '+' : ''}${value}`}
            </span>
          ))}
        </div>
      )}
      {event.type === 'quest_complete' && (
        <div className="event-content quest-complete">
          🎉 任务完成：{event.quest_name}
        </div>
      )}
    </motion.div>
  )
}

// 开始界面
function StartScreen({ onStart }) {
  return (
    <motion.div 
      className="start-screen"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
    >
      <motion.h1 
        className="game-title"
        initial={{ y: -50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.2, type: "spring", stiffness: 100 }}
      >
        <span className="title-accent">保安</span>追爱记
      </motion.h1>
      
      <motion.p 
        className="game-subtitle"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
      >
        一个搞笑、抽象的恋爱喜剧游戏
      </motion.p>
      
      <motion.div
        className="story-intro"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.8 }}
      >
        <p>你叫李康，是小区的保安队长，35岁单身多年...</p>
        <p>某天，小区来了一位新业主——林小美，高冷女神范。</p>
        <p>从她第一次经过保安亭的那一刻起，</p>
        <p>你就知道——这就是命中注定的缘分！</p>
      </motion.div>
      
      <motion.button
        className="start-button"
        onClick={onStart}
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        transition={{ delay: 1.2, type: "spring", stiffness: 200 }}
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.95 }}
      >
        开始游戏
      </motion.button>
    </motion.div>
  )
}

// 游戏场景组件
function GameScene({ scene, onSelectOption, options, isLoading, isBranch, streamingContent }) {
  const renderContent = () => {
    const content = streamingContent || scene
    if (!content) return null
    
    return content.split('\n').map((line, index) => {
      if (!line.trim()) return <br key={index} />
      return (
        <p key={index} className="story-line">
          {line}
        </p>
      )
    })
  }

  return (
    <motion.div 
      className="game-scene"
      initial={{ opacity: 0, x: 50 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ type: "spring", stiffness: 100 }}
    >
      {isBranch && (
        <motion.div 
          className="branch-badge"
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ type: "spring", stiffness: 200 }}
        >
          ⚡ 分支场景
        </motion.div>
      )}
      
      <div className="scene-content">
        {renderContent()}
        
        {isLoading && !streamingContent && (
          <div className="loading-indicator">
            <span className="loading-dots">
              <span></span><span></span><span></span>
            </span>
            AI 正在生成中...
          </div>
        )}
      </div>
      
      <div className="options-container">
        <AnimatePresence>
          {!isLoading && options.length > 0 && options.map((option, index) => (
            <motion.button
              key={index}
              className="option-button"
              onClick={() => onSelectOption(index)}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              whileHover={{ scale: 1.02, x: 10 }}
              whileTap={{ scale: 0.98 }}
            >
              <span className="option-number">{index + 1}</span>
              {option}
            </motion.button>
          ))}
        </AnimatePresence>
      </div>
    </motion.div>
  )
}

// 主应用
function App() {
  const [gameState, setGameState] = useState('start')
  const [scene, setScene] = useState('')
  const [streamingContent, setStreamingContent] = useState('')
  const [options, setOptions] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [isBranch, setIsBranch] = useState(false)
  const [turnCount, setTurnCount] = useState(0)
  const [player, setPlayer] = useState({
    name: '李康',
    hp: 100,
    max_hp: 100,
    money: 100,
    charm: 50,
    embarrassment: 0,
    energy: 100,
    max_energy: 100,
    day: 1
  })
  const [activeQuests, setActiveQuests] = useState([])
  const [lastEvent, setLastEvent] = useState(null)
  const API_BASE = 'http://localhost:8000'

  const startGame = async () => {
    setGameState('playing')
    setTurnCount(0)
    setStreamingContent('')
    setIsLoading(true)
    setIsBranch(false)
    setLastEvent(null)
    
    try {
      const response = await fetch(`${API_BASE}/api/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      })
      
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      
      let fullContent = ''
      
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        
        const text = decoder.decode(value)
        const lines = text.split('\n')
        
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              
              if (data.type === 'scene') {
                fullContent += data.content
                setStreamingContent(fullContent)
              } else if (data.type === 'options') {
                setOptions(data.content)
              } else if (data.type === 'state') {
                updateGameState(data.content)
              } else if (data.type === 'done') {
                setScene(fullContent)
                setStreamingContent('')
              }
            } catch (e) {
              console.error('Parse error:', e)
            }
          }
        }
      }
    } catch (error) {
      console.error('Error starting game:', error)
      setScene('游戏加载中...（后端服务未启动）')
      setOptions(['等待后端服务...'])
    }
    setIsLoading(false)
  }

  const handleOptionSelect = async (optionIndex) => {
    const selectedOption = options[optionIndex]
    setIsLoading(true)
    setStreamingContent('')
    
    try {
      const response = await fetch(`${API_BASE}/api/select`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ option: selectedOption })
      })
      
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      
      let fullContent = ''
      
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        
        const text = decoder.decode(value)
        const lines = text.split('\n')
        
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              
              if (data.type === 'scene') {
                fullContent += data.content
                setStreamingContent(fullContent)
              } else if (data.type === 'options') {
                setOptions(data.content)
              } else if (data.type === 'state') {
                updateGameState(data.content)
              } else if (data.type === 'event') {
                setLastEvent(data.content)
              } else if (data.type === 'done') {
                setScene(fullContent)
                setStreamingContent('')
                setTurnCount(data.content.turn)
                setIsBranch(data.content.is_branch)
              }
            } catch (e) {
              console.error('Parse error:', e)
            }
          }
        }
      }
    } catch (error) {
      console.error('Error selecting option:', error)
      setScene('发生错误，请重试...')
    }
    setIsLoading(false)
  }

  const updateGameState = (state) => {
    if (state.player) {
      setPlayer(state.player)
    }
    if (state.active_quests) {
      setActiveQuests(state.active_quests)
    }
  }

  return (
    <div className="app">
      <BackgroundEffects />
      
      <header className="game-header">
        <h1>保安追爱记</h1>
        {gameState === 'playing' && (
          <span className="turn-counter">第 {turnCount + 1} 轮</span>
        )}
      </header>
      
      {gameState === 'playing' && (
        <PlayerStatus player={player} />
      )}
      
      <main className="game-main">
        <AnimatePresence mode="wait">
          {gameState === 'start' && (
            <StartScreen key="start" onStart={startGame} />
          )}
          
          {gameState === 'playing' && (
            <GameScene 
              key="game"
              scene={scene}
              options={options}
              isLoading={isLoading}
              isBranch={isBranch}
              streamingContent={streamingContent}
              onSelectOption={handleOptionSelect}
            />
          )}
        </AnimatePresence>
      </main>
      
      {gameState === 'playing' && (
        <QuestPanel 
          quests={[]} 
          activeQuests={activeQuests} 
        />
      )}
      
      <EventToast 
        event={lastEvent} 
        onClose={() => setLastEvent(null)} 
      />
    </div>
  )
}

export default App
